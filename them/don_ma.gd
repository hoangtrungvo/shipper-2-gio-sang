extends Node3D
## Bộ luật dùng chung cho 100 đơn: thường, một tiếng còi, người có bóng, giao xong chạy,
## đừng ngoái, im lặng chờ. Đơn của đêm nằm ở game.DON[0..2][4] = {luat, ket, h, khu}.

const DonHang := preload("res://them/don_hang.gd")
const HAN_CHAY := 7.0
const XA_THOAT := 26.0

var game: Node3D
var kho: Dictionary = {}
var bay: Node3D                 # đồ bày ở chỗ giao của đơn hiện tại
var luat := -1
var tam := Vector3.ZERO         # chỗ giao
var h := Vector3.FORWARD        # dọc đường
var p := Vector3.RIGHT          # ra lề
var le := 3.0

var khach: Array[Node3D] = []
var thiet := 0
var nhan_t := 0.0
var da_nhac := false
var so_coi := 0
var quan_t := 0.0
var cho_t := 0.0
var cho_lai := -1               # đơn vừa giao mà chưa thoát: chết thì làm lại đơn đó
var ket := ""                   # chuyện kể sau khi giao
var ket_t := 0.0
var chay_t := -1.0
var goc_chay := Vector3.ZERO
var ma: Array[Node3D] = []
var giay_bay: Array[MeshInstance3D] = []
var ly_do := ""
var den_them: Array = []
var t := 0.0

var chu_dan: Label
var hop_dan: PanelContainer
var chu_ket: Label
var phu: ColorRect


func _ready() -> void:
	var g: Node = (load("res://mo_hinh/don_ma.glb") as PackedScene).instantiate()
	for mi in g.find_children("*", "MeshInstance3D", true, false):
		kho[String(mi.name)] = mi.duplicate()
	g.free()
	_dung_chay()
	_dung_ui()
	game.chuyen.connect(_nghe)


func _exit_tree() -> void:
	for n in kho.values():
		n.free()


func _mon(cha: Node3D, ten: String, o: Vector3, xoay := 0.0) -> Node3D:
	var n: Node3D = kho[ten].duplicate()
	cha.add_child(n)
	n.position = o
	n.rotation = Vector3(0, xoay, 0)
	return n


func _dia(cha: Node3D, o: Vector3, ban_kinh: float, c: Color, co := Vector3.ONE) -> void:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	var tru := CylinderMesh.new()
	tru.top_radius = ban_kinh
	tru.bottom_radius = ban_kinh
	tru.height = 0.004
	tru.rings = 0
	var mi := MeshInstance3D.new()
	mi.mesh = tru
	mi.material_override = m
	mi.position = o
	mi.scale = co
	cha.add_child(mi)


func _dung_chay() -> void:
	var vl := StandardMaterial3D.new()
	vl.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	vl.cull_mode = BaseMaterial3D.CULL_DISABLED
	vl.albedo_color = Color(0.75, 0.6, 0.2)
	var q := QuadMesh.new()
	q.size = Vector2(0.09, 0.14)
	for i in 28:
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.material_override = vl
		mi.visible = false
		add_child(mi)
		giay_bay.append(mi)
	for i in 4:
		ma.append(game._ma())


func _dung_ui() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)
	phu = ColorRect.new()
	phu.color = Color(0, 0, 0, 0)
	phu.set_anchors_preset(Control.PRESET_FULL_RECT)
	phu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(phu)
	var nen := StyleBoxFlat.new()
	nen.bg_color = Color(0.12, 0.08, 0.03, 0.82)
	nen.set_corner_radius_all(12)
	nen.set_content_margin_all(10)
	nen.border_width_left = 4
	nen.border_color = Color(1.0, 0.72, 0.25)
	hop_dan = PanelContainer.new()
	hop_dan.add_theme_stylebox_override("panel", nen)
	hop_dan.position = Vector2(1000, 300)
	hop_dan.size.x = 260
	ui.add_child(hop_dan)
	chu_dan = Label.new()
	chu_dan.add_theme_font_size_override("font_size", 15)
	chu_dan.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	chu_dan.custom_minimum_size = Vector2(236, 0)
	chu_dan.add_theme_color_override("font_color", Color(1.0, 0.9, 0.7))
	hop_dan.add_child(chu_dan)
	chu_ket = Label.new()                 # đoạn kết của câu chuyện
	chu_ket.add_theme_font_size_override("font_size", 19)
	chu_ket.add_theme_color_override("font_color", Color(0.86, 0.93, 1.0))
	chu_ket.add_theme_color_override("font_outline_color", Color.BLACK)
	chu_ket.add_theme_constant_override("outline_size", 7)
	chu_ket.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	chu_ket.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	chu_ket.position = Vector2(290, 265)
	chu_ket.size = Vector2(690, 90)
	ui.add_child(chu_ket)


func _den(o: Vector3, mau: Color, manh: float) -> void:
	var muc := [o, mau, manh]
	den_them.append(muc)
	game.cot.append(muc)


func _don_dep() -> void:
	if bay:
		bay.queue_free()
		bay = null
	for muc: Array in den_them:
		game.cot.erase(muc)
	den_them.clear()
	khach.clear()


# bày đồ cho đơn đang giao
func _dat_don() -> void:
	_don_dep()
	luat = -1
	so_coi = 0
	quan_t = 0.0
	cho_t = 0.0
	nhan_t = 0.0
	da_nhac = false
	var n: int = game.da_giao
	if n >= 3 or game.DON[n].size() < 5:
		return
	var d: Array = game.DON[n]
	var m: Dictionary = d[4]
	luat = m.luat
	tam = d[2]
	h = m.h
	p = Vector3(-h.z, 0, h.x)
	le = game.RONG[m.khu] / 2.0 - 0.6
	bay = Node3D.new()
	add_child(bay)
	var nhin := atan2(-p.x, -p.z)            # đứng ở lề, quay ra đường
	match luat:
		0, 4:
			_mon(bay, "nguoi", tam + p * le, nhin)
			_den(tam + p * (le - 0.4) + Vector3(0, 2.6, 0), Color(1.0, 0.75, 0.45), 1.6)
		1:
			khach.append(_mon(bay, "nguoi", tam + p * (le + 1.6), nhin))
			khach[0].visible = false
			_den(tam + p * le + Vector3(0, 2.2, 0), Color(1.0, 0.68, 0.32), 0.8)
		2:
			thiet = randi() % 3
			for i in 3:
				var o := tam + h * (i - 1) * 7.0 + p * le * (1.0 if i != 1 else -1.0)
				var vao := (tam + h * (i - 1) * 7.0 - o).normalized()
				_dia(bay, o + vao * 0.35 + Vector3(0, 0.03, 0), 1.15, Color(1.0, 0.72, 0.38, 0.42))
				if i == thiet:
					_dia(bay, o + vao * 0.62 + Vector3(0, 0.042, 0), 0.34, Color(0, 0, 0, 0.92), Vector3(1.0, 1.0, 2.5))
				khach.append(_mon(bay, "nguoi", o))
				_den(o + vao * 0.8 + Vector3(0, 2.6, 0), Color(1.0, 0.75, 0.45), 1.5)
		3:
			_mon(bay, "ban_tho", tam + p * (le + 0.3), nhin + PI)
			for k: float in [-1.4, 1.4]:
				_mon(bay, "long_den", tam + p * le + h * k + Vector3(0, 3.4, 0), nhin)
			_den(tam + p * (le - 0.5) + Vector3(0, 1.9, 0), Color(1.0, 0.36, 0.14), 2.0)
		5:
			_den(tam + p * le + Vector3(0, 2.4, 0), Color(0.55, 0.7, 1.0), 1.2)


func _nghe(ten: String) -> void:
	match ten:
		"don_moi":
			_dat_don()
		"giao_xong":
			_giao_xong()
		"coi":
			_nghe_coi()
		"bat_dau_bat":
			if cho_lai >= 0:
				game.get_script().da_giao = cho_lai
				cho_lai = -1


func _giao_xong() -> void:
	var n: int = game.da_giao            # chưa tăng
	if n >= 3 or game.DON[n].size() < 5:
		return
	var m: Dictionary = game.DON[n][4]
	ket = tr(m.ket)
	ket_t = 8.0
	if m.luat == 3:
		cho_lai = n
		_bat_dau_chay()
	elif m.luat == 4:
		cho_lai = n
		game.su_kien = "sau"
		game.su_kien_t = 0.0
		game.ma_sau.visible = true
		ket += "\n" + tr("Yên sau nặng xuống. ĐỪNG NGOÁI LẠI.")


func _nghe_coi() -> void:
	if game.trang_thai != "chay" or luat < 0:
		return
	var xa := Vector2(tam.x - game.vi_tri.x, tam.z - game.vi_tri.z).length()
	if luat == 5 and xa < 15.0:
		_thua.call_deferred(tr("Tiếng còi làm thứ trong nhà tỉnh giấc."))
	elif luat == 1 and xa < 9.0:
		so_coi += 1
		if so_coi == 1:
			quan_t = 0.0
			khach[0].visible = true
		else:
			_thua.call_deferred(tr("Hai tiếng còi. Thứ ra nhận hủ tiếu không phải chủ quán."))


func duoc_giao(so_don: int) -> bool:
	if so_don >= 3:
		return true
	match luat:
		1:
			if so_coi == 1 and quan_t >= 2.5:
				return true
			if so_coi == 0 and game.chu_loi.text == "":
				game.loi(tr("Chưa ai ra. Bóp còi một tiếng (Space)."), 1.5)
			return false
		2:
			return false                    # tự giao ở _chon_nguoi
		5:
			if cho_t >= 3.0:
				return true
			if game.chu_loi.text == "":
				game.loi(tr("Đứng yên chờ..."), 0.8)
			return false
	return true


func _thua(vi_sao: String) -> void:
	if game.trang_thai != "chay":
		return
	ly_do = vi_sao
	for m in ma:
		m.visible = false
	phu.color.a = 0.0
	game._bat()


func _chon_nguoi(dt: float) -> void:
	var o: Vector3 = game.vi_tri
	if Vector2(o.x - tam.x, o.z - tam.z).length() < 34.0:
		game.cot_dich.visible = false
		if not da_nhac:
			da_nhac = true
			game.keu("ting")
			game.loi(tr("App mất định vị. Ba người cùng vẫy. Nhìn dưới chân họ."), 6.0)
	var ai := -1
	for i in 3:
		var k := khach[i]
		var toi := o - k.position
		k.rotation.y = atan2(toi.x, toi.z)
		k.position.y = 0.0 if i == thiet else 0.3 + sin(t * 1.7 + i * 2.0) * 0.05   # người giả không chạm đất
		if Vector2(toi.x, toi.z).length() < 4.6:
			ai = i
	if ai < 0 or absf(game.v) >= 0.8:
		nhan_t = 0.0
		return
	if nhan_t == 0.0:
		game.loi(tr("Người đó đưa tay ra nhận...  (còn kịp chạy: W)"), 1.6)
	nhan_t += dt
	if nhan_t < 1.5:
		return
	if ai != thiet:
		_thua(tr("Người đó không có bóng."))
		return
	game.keu("ting")
	game.chuyen.emit("giao_xong")
	game.get_script().da_giao += 1
	game.su_kien_t = 0.0
	game._don_moi()


func _chu_quan_ra(dt: float) -> void:
	if so_coi == 0:
		return
	quan_t += dt
	var k := smoothstep(0.0, 2.5, quan_t)
	khach[0].position = (tam + p * (le + 1.6)).lerp(tam + p * le, k)
	khach[0].position.y = lerpf(-1.5, 0.0, minf(quan_t / 1.2, 1.0))


func _bat_dau_chay() -> void:
	chay_t = 0.0
	goc_chay = tam
	var truoc := Vector3(-sin(game.quay), 0, -cos(game.quay))
	var ngang := Vector3(-truoc.z, 0, truoc.x)
	var cho_ra := [truoc * 7.0 + ngang * 4.5, truoc * 9.0 - ngang * 4.0, truoc * 1.0 - ngang * 7.5, truoc * -7.0 + ngang * 2.0]
	for i in ma.size():
		ma[i].position = game.vi_tri + cho_ra[i] + Vector3(0, -1.8, 0)
		ma[i].visible = true
	for g in giay_bay:
		g.visible = true
	game.keu("ru", 0.8)


func _het_chay() -> void:
	chay_t = -1.0
	phu.color.a = 0.0
	for m in ma:
		m.visible = false
	for g in giay_bay:
		g.visible = false


func _chay_khoi(dt: float) -> void:
	chay_t += dt
	game.su_kien_t = 0.0
	for i in ma.size():
		var m := ma[i]
		var toi: Vector3 = game.vi_tri - m.position
		toi.y = 0.0
		m.position.y = lerpf(-1.8, 0.0, clampf((chay_t - i * 0.2) / 1.2, 0.0, 1.0))
		m.rotation.y = atan2(toi.x, toi.z)
		if chay_t > 1.2:
			m.position += toi.normalized() * minf(1.4 * dt, toi.length())
			if toi.length() < 1.2 and absf(game.v) < 3.0:
				_het_chay()
				_thua(tr("Bạn nán lại quá lâu."))
				return
	for i in giay_bay.size():
		var a := t * (1.3 + i % 5 * 0.25) + i * 0.9
		var r := 1.5 + (i % 7) * 0.55
		giay_bay[i].position = goc_chay + Vector3(cos(a) * r, 0.3 + fmod(chay_t * 0.5 + i * 0.37, 2.6), sin(a) * r)
		giay_bay[i].rotation = Vector3(a * 2.0, a, a * 1.3)
	var xa := Vector2(game.vi_tri.x - goc_chay.x, game.vi_tri.z - goc_chay.z).length()
	var k := clampf(chay_t / HAN_CHAY, 0.0, 1.0)
	phu.color = Color(0.05, 0.3, 0.18, k * 0.45 * (0.8 + 0.2 * sin(t * (6.0 + k * 10.0))))
	if fmod(chay_t, lerpf(1.1, 0.35, k)) < dt:
		game.keu("lach", 0.4)
	if xa > XA_THOAT:
		_het_chay()
		cho_lai = -1
		game.loi(tr("Thoát rồi."), 3.0)
	elif chay_t >= HAN_CHAY:
		_het_chay()
		_thua(tr("Bạn nán lại quá lâu."))


func _process(dt: float) -> void:
	t += dt
	var n: int = game.da_giao
	var chu := ""
	if n < 3 and game.DON[n].size() >= 5:
		chu = tr(DonHang.LUAT[game.DON[n][4].luat])
	chu_dan.text = tr("✉  Dặn thêm:\n") + chu if chu != "" else ""
	hop_dan.visible = game.trang_thai == "chay" and chu != ""
	ket_t -= dt
	chu_ket.text = ket if ket_t > 0.0 and game.trang_thai == "chay" else ""
	if game.trang_thai != "chay":
		phu.color.a = 0.0
		if game.trang_thai == "het" and ly_do != "":
			game.chu_man.text = tr("GIAO HÀNG THẤT BẠI  ★☆☆☆☆\n\n%s\n\nNhấn R để chạy lại (giữ số đơn đã giao)") % ly_do
		return
	if cho_lai >= 0 or n < 3:
		game.ma_cho = maxf(game.ma_cho, 8.0)
	# hết chuyến chở nhờ thì thoát
	if cho_lai >= 0 and chay_t < 0.0 and game.su_kien != "sau":
		cho_lai = -1
	if luat == 5:
		var xa := Vector2(tam.x - game.vi_tri.x, tam.z - game.vi_tri.z).length()
		cho_t = cho_t + dt if xa < 3.6 and absf(game.v) < 0.3 else 0.0
	elif luat == 2:
		_chon_nguoi(dt)
	elif luat == 1:
		_chu_quan_ra(dt)
	if chay_t >= 0.0:
		_chay_khoi(dt)
