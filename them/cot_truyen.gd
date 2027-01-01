extends Node

const NgonNgu := preload("res://them/ngon_ngu.gd")
## Cốt truyện: con chạy ship đêm kiếm 20 triệu viện phí cho mẹ.
## Nạp sẵn (autoload) nên giữ được tiền khi đổi cảnh phố <-> chung cư. Tắt game là mất.

const DonHang := preload("res://them/don_hang.gd")
const CAN := 20_000_000
# 0..2: ba đơn ngoài phố, 3: phòng 704, 4: tầng 13
const TRA := [0, 0, 0, 2_000_000, 3_000_000]      # 0..2 tính theo luật của đơn
const LY_DO := ["Khách trả công", "Khách trả công", "Khách trả công", "Đơn 704", "Phong bì ở tầng 13"]
const PHAT := 100_000          # mỗi lần va quẹt

var quy := 0                   # tiền các đêm trước
var dem := 1
var da_tra := {}               # đơn đêm nay đã được trả: số đơn -> tiền
var dem_don: Array = []        # ba đơn của đêm nay: [luật, số chuyện, số chỗ]
var da_giao_xong := {}         # chuyện đã giao ở các đêm trước, không bốc lại
var da_toi := {}               # nơi mới đã đi qua mấy đêm, để đêm sau đổi chỗ khác
var phat := 0
var da_xem := false
var xong := false              # đã gom đủ và đã hiện màn kết

var canh: Node                 # cảnh đang theo dõi
var truoc := ""
var lop: CanvasLayer
var hop: PanelContainer
var chu_tien: Label
var thanh: ProgressBar
var chu_bao: Label
var bao_con := 0.0
var man: ColorRect
var chu_man: Label
var ngon := "vi"
var tam_dung: Control
var nut_dung: Array[Button] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var cf := ConfigFile.new()
	if cf.load("user://cai_dat.cfg") == OK:
		ngon = cf.get_value("chung", "ngon_ngu", "vi")
	NgonNgu.nap(ngon)
	DonHang.nap_dich()
	_dung_ui()
	_dung_tam_dung()


func doi_tieng() -> void:
	ngon = "en" if ngon == "vi" else "vi"
	NgonNgu.nap(ngon)
	var cf := ConfigFile.new()
	cf.set_value("chung", "ngon_ngu", ngon)
	cf.save("user://cai_dat.cfg")


# chơi lại từ đầu: trả tiền, đơn, đêm về số không
func xoa() -> void:
	quy = 0
	dem = 1
	da_tra.clear()
	dem_don.clear()
	da_giao_xong.clear()
	da_toi.clear()
	phat = 0
	xong = false
	da_xem = false
	load("res://duong.gd").da_giao = 0
	load("res://main.gd").don_dau = 1


func _dung_tam_dung() -> void:
	tam_dung = ColorRect.new()
	tam_dung.color = Color(0, 0.01, 0.02, 0.86)
	tam_dung.set_anchors_preset(Control.PRESET_FULL_RECT)
	tam_dung.visible = false
	lop.add_child(tam_dung)
	var cot := VBoxContainer.new()
	cot.position = Vector2(440, 240)
	cot.custom_minimum_size = Vector2(400, 0)
	cot.add_theme_constant_override("separation", 12)
	tam_dung.add_child(cot)
	for viec: Callable in [func() -> void: _tam_dung(false), func() -> void:
			doi_tieng()
			_chu_tam_dung(), func() -> void:
			_tam_dung(false)
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			get_tree().change_scene_to_file("res://menu.tscn")]:
		var b := Button.new()
		b.custom_minimum_size = Vector2(400, 54)
		b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		b.add_theme_font_size_override("font_size", 22)
		b.add_theme_stylebox_override("normal", _kieu(Color(0.05, 0.09, 0.12)))
		b.add_theme_stylebox_override("hover", _kieu(Color(0.1, 0.3, 0.22)))
		b.add_theme_stylebox_override("focus", _kieu(Color(0.1, 0.38, 0.26)))
		b.pressed.connect(viec)
		cot.add_child(b)
		nut_dung.append(b)


func _chu_tam_dung() -> void:
	var chu := [tr("Chạy tiếp"), tr("Ngôn ngữ: Tiếng Việt"), tr("Về màn hình chính")]
	for i in 3:
		nut_dung[i].text = tr(chu[i])


func _tam_dung(mo: bool) -> void:
	tam_dung.visible = mo
	get_tree().paused = mo
	if mo:
		_chu_tam_dung()
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		nut_dung[0].grab_focus()
	elif canh != null and is_instance_valid(canh) and canh.name == "main":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


# bốc ba đơn khác luật: hai đơn ở nơi mới (chỗ ít đi nhất trước), một đơn bất kỳ; giữ nguyên suốt đêm
func boc_don() -> void:
	dem_don.clear()
	var noi := DonHang.noi()
	var luat := range(DonHang.KHO.size())
	luat.shuffle()
	var tat: Array = range(noi.size())
	tat.shuffle()
	var moi: Array = tat.filter(func(c: int) -> bool: return noi[c].has("moi"))
	var lan := {}
	for c: int in moi:
		lan[c] = da_toi.get(noi[c].moi, 0) * 100 + lan.size()
	moi.sort_custom(func(x: int, y: int) -> bool: return lan[x] < lan[y])
	for l: int in luat:
		var con: Array = range(DonHang.KHO[l].size()).filter(func(i: int) -> bool: return not da_giao_xong.has("%d:%d" % [l, i]))
		if con.is_empty():
			continue
		for c: int in (moi if dem_don.size() < 2 else tat):
			var o: Vector3 = noi[c].o
			if dem_don.all(func(d: Array) -> bool: return noi[d[2]].o.distance_to(o) > 60.0 and noi[d[2]].khu != noi[c].khu) and o.distance_to(Vector3(0, 0, -12)) > 40.0:
				dem_don.append([l, con.pick_random(), c])
				break
		if dem_don.size() == 3:
			break


func gan_don(game: Node) -> void:
	if dem_don.size() < 3:
		boc_don()
	for k in 3:
		var d: Array = dem_don[k]
		var c: PackedStringArray = DonHang.KHO[d[0]][d[1]].split("|")
		var n: Dictionary = DonHang.noi()[d[2]]
		game.DON[k] = [c[0], n.ten, n.o, c[2], {"luat": d[0], "ket": c[4], "h": n.h, "khu": n.khu}]


func tien() -> int:
	var t := quy - phat
	for i in da_tra:
		t += da_tra[i]
	return maxi(t, 0)


static func dong(n: int) -> String:
	var s := str(absi(n))
	var r := ""
	while s.length() > 3:
		r = "." + s.right(3) + r
		s = s.left(-3)
	return ("-" if n < 0 else "") + s + r + "đ"


func _kieu(mau: Color, bo := 6) -> StyleBoxFlat:
	var k := StyleBoxFlat.new()
	k.bg_color = mau
	k.set_corner_radius_all(bo)
	return k


func _dung_ui() -> void:
	lop = CanvasLayer.new()
	lop.layer = 5
	add_child(lop)
	hop = PanelContainer.new()
	var nen := _kieu(Color(0.03, 0.05, 0.07, 0.86), 12)
	nen.set_content_margin_all(10)
	hop.add_theme_stylebox_override("panel", nen)
	hop.position = Vector2(440, 14)
	hop.custom_minimum_size = Vector2(400, 0)
	lop.add_child(hop)
	var cot := VBoxContainer.new()
	hop.add_child(cot)
	chu_tien = Label.new()
	chu_tien.add_theme_font_size_override("font_size", 17)
	chu_tien.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cot.add_child(chu_tien)
	thanh = ProgressBar.new()
	thanh.max_value = CAN
	thanh.show_percentage = false
	thanh.custom_minimum_size = Vector2(380, 10)
	thanh.add_theme_stylebox_override("background", _kieu(Color(0.12, 0.16, 0.19)))
	thanh.add_theme_stylebox_override("fill", _kieu(Color(0.3, 0.9, 0.55)))
	cot.add_child(thanh)
	chu_bao = Label.new()
	chu_bao.add_theme_font_size_override("font_size", 22)
	chu_bao.add_theme_color_override("font_outline_color", Color.BLACK)
	chu_bao.add_theme_constant_override("outline_size", 7)
	chu_bao.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	chu_bao.position = Vector2(340, 88)
	chu_bao.size = Vector2(600, 40)
	lop.add_child(chu_bao)
	man = ColorRect.new()
	man.color = Color(0.008, 0.012, 0.018, 0.97)
	man.set_anchors_preset(Control.PRESET_FULL_RECT)
	man.visible = false
	lop.add_child(man)
	chu_man = Label.new()
	chu_man.add_theme_font_size_override("font_size", 25)
	chu_man.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	chu_man.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	chu_man.set_anchors_preset(Control.PRESET_FULL_RECT)
	man.add_child(chu_man)


func _hien_man(chu: String) -> void:
	chu_man.text = chu
	man.visible = true
	get_tree().paused = true


func _dong_man() -> void:
	man.visible = false
	get_tree().paused = false


func _mo_dau() -> void:
	da_xem = true
	_hien_man(tr("1 GIỜ 40 SÁNG\n\nTin nhắn từ bệnh viện:\n\"Mẹ anh/chị cần mổ trong tuần. Tạm ứng viện phí: 20.000.000đ.\"\n\nTrong ví còn đúng 35 ngàn.\nMẹ dặn: \"Khuya rồi thì đừng chạy nữa con.\"\n\nNhưng đơn đêm trả gấp mười.\n\n\n[ Enter — bật app nhận đơn ]"))


func _input(ev: InputEvent) -> void:
	if not (ev is InputEventKey and ev.pressed and not ev.echo):
		return
	if not man.visible:
		var trong_game: bool = canh != null and is_instance_valid(canh) and canh.get("trang_thai") != null
		if ev.physical_keycode == KEY_ESCAPE and trong_game:
			get_viewport().set_input_as_handled()
			_tam_dung(not tam_dung.visible)
		return
	get_viewport().set_input_as_handled()
	if ev.physical_keycode != KEY_ENTER:
		return
	if xong:                            # màn kết: chơi lại từ đầu
		xoa()
		_dong_man()
		get_tree().change_scene_to_file("res://duong.tscn")
	else:
		_dong_man()


func _bao(chu: String, mau: Color) -> void:
	chu_bao.text = chu
	chu_bao.modulate = mau
	bao_con = 3.5


func _tra(don: int) -> void:
	if da_tra.has(don):
		return
	var tien_cong: int = TRA[don] if don >= 3 else DonHang.TRA[dem_don[don][0]]
	da_tra[don] = tien_cong
	_bao("+%s  ·  %s" % [dong(tien_cong), tr(LY_DO[don])], Color(0.45, 1.0, 0.6))


func _nghe_pho(ten: String) -> void:
	match ten:
		"giao_xong":
			_tra(canh.da_giao)
		"va_cham":
			phat += PHAT
			_bao("-%s  ·  %s" % [dong(PHAT), tr("Đền xe")], Color(1.0, 0.45, 0.4))
		"thua":
			for i: int in da_tra.keys():          # thua ở đơn nào thì đơn đó chưa được tính
				if i >= canh.da_giao and i < 3:
					da_tra.erase(i)


func _vao_canh(c: Node) -> void:
	canh = c
	truoc = ""
	if c.has_signal("chuyen"):
		c.chuyen.connect(_nghe_pho)
		if not da_xem:
			_mo_dau()


func _process(dt: float) -> void:
	var c := get_tree().current_scene
	if c != canh and c != null and c.is_node_ready():
		_vao_canh(c)
	if bao_con > 0.0 and not get_tree().paused:
		bao_con -= dt
		if bao_con <= 0.0:
			chu_bao.text = ""
	var t := tien()
	chu_tien.text = tr("VIỆN PHÍ CỦA MẸ   %s / %s      Đêm %d") % [dong(t), dong(CAN), dem]
	thanh.value = t
	hop.visible = canh != null and is_instance_valid(canh) and canh.get("trang_thai") != null and not man.visible
	chu_bao.visible = not man.visible
	if canh == null or not is_instance_valid(canh) or canh.has_signal("chuyen") or canh.get("trang_thai") == null:
		return
	# trong chung cư: theo dõi main.gd
	var tt: String = canh.trang_thai
	if tt == truoc:
		return
	truoc = tt
	if tt == "xuong":
		_tra(3)
	elif tt == "het" and canh.chu_man.text.begins_with(tr("HẾT CA")):
		_tra(4)
		_het_ca()


func _het_ca() -> void:
	var man_cu := canh
	await get_tree().create_timer(4.0).timeout
	if canh != man_cu:
		return
	var t := tien()
	quy = t
	for d: Array in dem_don:
		da_giao_xong["%d:%d" % [d[0], d[1]]] = true
		var n: Dictionary = DonHang.noi()[d[2]]
		if n.has("moi"):
			da_toi[n.moi] = da_toi.get(n.moi, 0) + 1
	dem_don.clear()
	da_tra.clear()
	phat = 0
	if t >= CAN:
		xong = true
		_hien_man(tr("ĐỦ RỒI.\n\n%s\n\n6 giờ sáng, đóng viện phí xong.\nMẹ mở mắt, hỏi câu đầu tiên:\n\"Con ăn gì chưa?\"\n\n... Điện thoại lại rung: \"Đơn mới — tầng 13.\"\nBạn tắt máy.\n\n\n[ Enter — chơi lại từ đầu ]") % dong(t))
	else:
		_hien_man(tr("Hết đêm %d.\n\nTrong ví: %s\nCòn thiếu: %s\n\nTối mai chạy tiếp.\n\n\n[ Enter ]") % [dem, dong(t), dong(CAN - t)])
		dem += 1
		await get_tree().process_frame
		while man.visible:
			await get_tree().process_frame
		load("res://duong.gd").da_giao = 0
		get_tree().change_scene_to_file("res://duong.tscn")
