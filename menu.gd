extends Node3D
## Màn hình chính: hẻm mưa thật trong game, xe chờ dưới đèn, có người đứng tít xa. Menu kiểu phiếu đơn hàng.

const GD := preload("res://them/giao_dien.gd")
const AM := preload("res://them/am_thanh.gd")
const DonHangMenu := preload("res://them/don_hang.gd")

var cam: Camera3D
var ma: Node3D
var den_xa: OmniLight3D
var den_gan: OmniLight3D
var gio := 0.0
var ui: CanvasLayer
var ten_lon: Label
var ten_nho: Label
var cau_dan: Label
var bao_don: Label
var goi_y: Label
var cot: VBoxContainer
var bang: PanelContainer
var chu_bang: Label
var nut_quay: Button
var vi: Node
var dam: SystemFont
var thuong: SystemFont
var bien: Control                # khung biển đèn ống quanh tiêu đề
var the_tin: Control             # thẻ tin nhắn của khách ở góc phải
var tin_dau: Label
var tin_mon: Label
var tin_chu: Label
var tin: PackedStringArray
var tin_t := 0.0
var toi_man: ColorRect           # màn đen mờ vào / mờ ra
var chop: OmniLight3D            # chớp trời
var moi_chop := 9.0
var chop_t := 9.0
var dang_di := false


func _ready() -> void:
	vi = get_node("/root/CotTruyen")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_canh_3d()
	_giao_dien()
	_the_tin()
	_am_nen()
	_ve_chu()
	toi_man = ColorRect.new()
	toi_man.color = Color.BLACK
	toi_man.set_anchors_preset(Control.PRESET_FULL_RECT)
	toi_man.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(toi_man)
	create_tween().tween_property(toi_man, "color:a", 0.0, 0.9)


func _am_nen() -> void:
	AM.chan_vo()
	for m: Array in [["mua", 0.55], ["dem", 0.5], ["nhac_menu", 0.75]]:
		var p := AM.vong(self, m[0])
		p.seek(0.0)
		create_tween().tween_property(p, "volume_linear", m[1], 2.5)


# thẻ tin nhắn: lời dặn của một đơn bất kỳ trong 100 đơn, vài giây đổi một lần
func _the_tin() -> void:
	the_tin = MarginContainer.new()
	the_tin.position = Vector2(828, 560)
	the_tin.custom_minimum_size = Vector2(420, 0)
	for k in ["margin_left", "margin_right"]:
		the_tin.add_theme_constant_override(k, 18)
	the_tin.add_theme_constant_override("margin_top", 13)
	the_tin.add_theme_constant_override("margin_bottom", 20)
	ui.add_child(the_tin)
	var dung := VBoxContainer.new()
	dung.add_theme_constant_override("separation", 3)
	the_tin.add_child(dung)
	tin_dau = _chu(dung, 12, GD.LUC, dam)
	tin_mon = _chu(dung, 16, GD.KEM, dam)
	tin_chu = _chu(dung, 14, GD.MO, thuong)
	tin_chu.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tin_chu.custom_minimum_size.x = 384
	the_tin.draw.connect(func() -> void: GD.ve_phieu(the_tin, the_tin.size, GD.NEN, GD.LUC))
	_doi_tin()


func _doi_tin() -> void:
	var nhom: Array = DonHangMenu.KHO.pick_random()
	tin = String(nhom.pick_random()).split("|")
	tin_t = 9.0
	_ve_tin()
	the_tin.modulate.a = 0.0
	the_tin.position.x = 868.0
	var tw := create_tween().set_parallel(true)
	tw.tween_property(the_tin, "modulate:a", 1.0, 0.5).set_delay(0.5)
	tw.tween_property(the_tin, "position:x", 828.0, 0.5).set_delay(0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _ve_tin() -> void:
	var en: bool = vi.ngon == "en"
	tin_dau.text = "●  %s   ·   %s" % [tr("TIN NHẮN TỪ KHÁCH"), tr("vừa xong")]
	tin_mon.text = tin[1 if en else 0]
	tin_chu.text = "\"%s\"" % tin[3 if en else 2]
	the_tin.queue_redraw()


# ---------- cảnh nền ----------
func _canh_3d() -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.012, 0.022, 0.038)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.35, 0.5, 0.75)
	e.ambient_light_energy = 0.4
	var troi := PanoramaSkyMaterial.new()
	troi.panorama = load("res://tex_game/that/troi.png")
	var sky := Sky.new()
	sky.sky_material = troi
	e.sky = sky
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.fog_enabled = true
	e.fog_light_color = Color(0.04, 0.07, 0.1)
	e.fog_density = 0.04
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	var kho := {}
	var goi: Node = (load("res://mo_hinh/pho.glb") as PackedScene).instantiate()
	for mi in goi.find_children("*", "MeshInstance3D", true, false):
		kho[String(mi.name)] = mi
	var dat := func(ten: String, o: Vector3, q := 0.0) -> Node3D:
		var n: Node3D = kho[ten].duplicate()
		add_child(n)
		n.position = o
		n.rotation = Vector3(0, q, 0)
		return n
	var nhua := StandardMaterial3D.new()
	nhua.albedo_texture = load("res://tex_game/that/duong.jpg")
	nhua.normal_enabled = true
	nhua.normal_texture = load("res://tex_game/that/duong_n.png")
	nhua.roughness_texture = load("res://tex_game/that/duong_r.png")
	nhua.uv1_triplanar = true
	nhua.uv1_world_triplanar = true
	nhua.uv1_scale = Vector3(0.22, 0.22, 0.22)
	for i in 14:
		var mi := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(9, 0.1, 6)
		b.subdivide_width = 4
		b.subdivide_depth = 3
		mi.mesh = b
		mi.material_override = nhua
		mi.position = Vector3(0, -0.05, 6.0 - i * 6.0)
		add_child(mi)
	for i in 18:
		var z := 8.0 - i * 4.02
		dat.call("nha_%d" % (i % 4), Vector3(-3.8, 0, z), PI / 2)
		dat.call("nha_%d" % ((i * 3 + 1) % 4), Vector3(3.8, 0, z), -PI / 2)
	dat.call("cot_dien", Vector3(-2.9, 0, -3.0))
	dat.call("cot_dien", Vector3(2.9, 0, -22.0), PI)
	dat.call("thung_rac", Vector3(-2.9, 0, -5.5))
	dat.call("xe_xanh", Vector3(2.9, 0, -8.0), 0.15)
	var xe: Node3D = dat.call("xe_do", Vector3(0.45, 0, -2.3), -0.75)
	# thùng giao hàng sau yên
	var xanh := StandardMaterial3D.new()
	xanh.albedo_color = Color(0.03, 0.3, 0.17)
	xanh.roughness = 0.3
	var sang := StandardMaterial3D.new()
	sang.albedo_color = Color(0.8, 0.85, 0.8)
	sang.emission_enabled = true
	sang.emission = Color(0.5, 0.55, 0.5)
	for m in [[Vector3(0.46, 0.42, 0.42), Vector3(0, 1.07, 0.52), xanh], [Vector3(0.47, 0.035, 0.43), Vector3(0, 1.13, 0.52), sang],
			[Vector3(0.3, 0.04, 0.44), Vector3(0, 0.84, 0.55), sang], [Vector3(0.05, 0.16, 0.05), Vector3(0, 0.77, 0.6), sang],
			[Vector3(0.48, 0.05, 0.44), Vector3(0, 1.30, 0.52), xanh]]:
		var h := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = m[0]
		h.mesh = b
		h.material_override = m[2]
		h.position = m[1]
		xe.add_child(h)
	goi.free()
	# người đứng tít cuối hẻm
	ma = (load("res://mo_hinh/ma_bo.glb") as PackedScene).instantiate()
	add_child(ma)
	ma.position = Vector3(-0.45, 0, -10.0)
	ma.find_child("toc_bo", true, false).visible = false
	var a: AnimationPlayer = ma.find_child("AnimationPlayer", true, false)
	a.get_animation("dung").loop_mode = Animation.LOOP_LINEAR
	a.play("dung")
	var den := func(o: Vector3, mau: Color, manh: float, xa: float) -> OmniLight3D:
		var l := OmniLight3D.new()
		l.position = o
		l.light_color = mau
		l.light_energy = manh
		l.omni_range = xa
		add_child(l)
		return l
	den_gan = den.call(Vector3(-1.6, 4.6, -3.0), Color(1.0, 0.66, 0.32), 3.0, 10.0)
	den_xa = den.call(Vector3(-0.45, 3.0, -9.0), Color(0.6, 0.85, 1.0), 3.5, 7.0)
	den.call(Vector3(1.7, 2.0, -1.2), Color(1.0, 0.75, 0.5), 1.8, 4.5)        # viền sáng cho chiếc xe
	den.call(Vector3(2.6, 2.4, -6.0), Color(1.0, 0.2, 0.5), 1.4, 7.0)
	den.call(Vector3(-2.4, 1.8, 0.5), Color(0.15, 0.7, 0.9), 0.9, 5.0)
	# quầng quanh bóng đèn và vệt màu loang trên đường ướt
	for q: Array in [[Vector3(-2.1, 4.5, -3.0), Color(1.0, 0.66, 0.32), 1.9], [Vector3(2.5, 2.4, -6.0), Color(1.0, 0.2, 0.5), 1.4],
			[Vector3(-0.45, 3.1, -9.6), Color(0.6, 0.85, 1.0), 1.2], [Vector3(2.4, 4.4, -22.0), Color(1.0, 0.66, 0.32), 1.6]]:
		var tam := QuadMesh.new()
		tam.size = Vector2.ONE * q[2]
		add_child(_sang(tam, Color(q[1], 0.6), q[0], true))
		var vet := PlaneMesh.new()
		vet.size = Vector2(1.1, 5.5)
		add_child(_sang(vet, Color(q[1], 0.34), Vector3(q[0].x * 0.7, 0.012, q[0].z + 1.6), false))
	chop = OmniLight3D.new()
	chop.position = Vector3(0, 11, -9)
	chop.omni_range = 30.0
	chop.light_color = Color(0.7, 0.8, 1.0)
	chop.light_energy = 0.0
	add_child(chop)
	# mưa
	var mua := CPUParticles3D.new()
	mua.amount = 500
	mua.lifetime = 0.55
	mua.preprocess = 1.0
	mua.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	mua.emission_box_extents = Vector3(5, 0.2, 9)
	mua.position = Vector3(0, 6, -6)
	mua.direction = Vector3(0.05, -1, 0)
	mua.spread = 2.0
	mua.initial_velocity_min = 11.0
	mua.initial_velocity_max = 13.0
	mua.gravity = Vector3.ZERO
	var giot := BoxMesh.new()
	giot.size = Vector3(0.004, 0.22, 0.004)
	var vm := StandardMaterial3D.new()
	vm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	vm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	vm.albedo_color = Color(0.65, 0.78, 0.95, 0.28)
	giot.material = vm
	mua.mesh = giot
	add_child(mua)
	cam = Camera3D.new()
	cam.fov = 52
	add_child(cam)


func _sang(luoi: Mesh, mau: Color, o: Vector3, quay_mat: bool) -> MeshInstance3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_texture = GD.quang_tron()
	m.albedo_color = Color(mau.r * mau.a, mau.g * mau.a, mau.b * mau.a)
	m.disable_fog = true
	if quay_mat:
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	var mi := MeshInstance3D.new()
	mi.mesh = luoi
	mi.material_override = m
	mi.position = o
	return mi


# ---------- giao diện ----------
func _chu(cha: Node, co: int, mau: Color, f: Font) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", co)
	l.add_theme_color_override("font_color", mau)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.75))
	l.add_theme_constant_override("shadow_offset_y", 3)
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	cha.add_child(l)
	return l


func _hop(mau: Color, vien: Color, trai := 0) -> StyleBoxFlat:
	var k := StyleBoxFlat.new()
	k.bg_color = mau
	k.border_color = vien
	k.border_width_left = trai
	k.set_corner_radius_all(6)
	k.content_margin_left = 22
	k.content_margin_right = 18
	k.content_margin_top = 9
	k.content_margin_bottom = 9
	return k


func _nut(ten: String, viec: Callable) -> Button:
	var b := Button.new()
	b.set_meta("ten", ten)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(390, 50)
	b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	b.add_theme_font_override("font", dam)
	b.add_theme_font_size_override("font_size", 20)
	b.add_theme_color_override("font_color", Color(0.78, 0.86, 0.9))
	for k in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(k, Color(0.04, 0.07, 0.07))
	b.add_theme_stylebox_override("normal", _hop(Color(0.03, 0.06, 0.08, 0.72), Color(0.25, 0.85, 0.55, 0.7), 4))
	var chon := _hop(Color(0.42, 0.98, 0.66, 0.96), Color(1.0, 0.8, 0.3), 12)
	b.add_theme_stylebox_override("hover", chon)
	b.add_theme_stylebox_override("pressed", chon)
	b.add_theme_stylebox_override("focus", chon)
	b.mouse_entered.connect(b.grab_focus)
	b.focus_entered.connect(func() -> void: GD.tieng(self, "ui_chon", 0.5))
	b.draw.connect(func() -> void:
		var dang_chon := b.has_focus()
		var mau := Color(0.03, 0.1, 0.07, 0.55) if dang_chon else Color(GD.LUC, 0.3)
		b.draw_dashed_line(Vector2(76, 8), Vector2(76, b.size.y - 8), mau, 1.5, 4.0)
		if dang_chon:
			var x := b.size.x - 24.0
			var y := b.size.y / 2.0
			b.draw_polyline(PackedVector2Array([Vector2(x - 5, y - 9), Vector2(x + 5, y), Vector2(x - 5, y + 9)]), Color(0.03, 0.1, 0.07), 4.0, true)
		else:
			b.draw_circle(Vector2(b.size.x - 22, b.size.y / 2.0), 2.5, Color(GD.LUC, 0.4)))
	b.pressed.connect(func() -> void:
		GD.tieng(self, "ui_nhan", 0.8)
		viec.call())
	cot.add_child(b)
	return b


func _giao_dien() -> void:
	dam = SystemFont.new()
	dam.font_names = PackedStringArray(["Segoe UI Black", "Arial Black", "Arial"])
	dam.font_weight = 900
	thuong = SystemFont.new()
	thuong.font_names = PackedStringArray(["Segoe UI", "Arial"])
	ui = CanvasLayer.new()
	add_child(ui)
	# dải tối bên trái cho chữ dễ đọc
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(0, 0.01, 0.02, 0.92), Color(0, 0.01, 0.02, 0.55), Color(0, 0, 0, 0)])
	g.offsets = PackedFloat32Array([0.0, 0.6, 1.0])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	var toi := TextureRect.new()
	toi.texture = gt
	toi.size = Vector2(760, 720)
	toi.stretch_mode = TextureRect.STRETCH_SCALE
	toi.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ui.add_child(toi)
	# tối bốn góc cho ảnh sâu hơn
	var goc := GD.vien_toi(Color(0, 0.005, 0.012, 0.75), 0.5)
	ui.add_child(goc)
	ui.move_child(goc, 0)
	# biển treo: ống đèn xanh, trăng khuyết, đồng hồ 02:00
	bien = Control.new()
	bien.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(bien)
	bien.draw.connect(_ve_bien)
	# tiêu đề kiểu biển đèn ống
	ten_lon = _chu(ui, 92, Color(0.93, 1.0, 0.96), dam)
	ten_lon.position = Vector2(66, 34)
	ten_lon.add_theme_color_override("font_outline_color", Color(0.1, 0.9, 0.55, 0.55))
	ten_lon.add_theme_constant_override("outline_size", 14)
	ten_lon.text = "SHIPPER"
	ten_nho = _chu(ui, 54, Color(1.0, 0.93, 0.9), dam)
	ten_nho.position = Vector2(72, 148)
	ten_nho.add_theme_color_override("font_outline_color", Color(1.0, 0.16, 0.3, 0.65))
	ten_nho.add_theme_constant_override("outline_size", 11)
	cau_dan = _chu(ui, 18, Color(0.72, 0.8, 0.86), thuong)
	cau_dan.position = Vector2(76, 232)
	bao_don = _chu(ui, 16, Color(1.0, 0.8, 0.35), dam)
	bao_don.position = Vector2(76, 272)
	cot = VBoxContainer.new()
	cot.position = Vector2(72, 306)
	cot.add_theme_constant_override("separation", 8)
	ui.add_child(cot)
	_nut("choi", _choi)
	if vi.da_xem:
		_nut("lai", _lai)
	_nut("cach", func() -> void: _mo_bang(true))
	_nut("tieng", func() -> void:
		vi.doi_tieng()
		_ve_chu())
	_nut("man", func() -> void:
		var day := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if day else DisplayServer.WINDOW_MODE_FULLSCREEN))
	_nut("thoat", func() -> void: get_tree().quit())
	goi_y = _chu(ui, 14, Color(0.55, 0.65, 0.72), thuong)
	goi_y.position = Vector2(76, 686)
	bang = PanelContainer.new()
	var nen := _hop(Color(0.025, 0.045, 0.06, 0.96), Color(0.25, 0.85, 0.55), 5)
	nen.set_content_margin_all(28)
	bang.add_theme_stylebox_override("panel", nen)
	bang.position = Vector2(560, 100)
	bang.custom_minimum_size = Vector2(640, 0)
	bang.visible = false
	ui.add_child(bang)
	var doc := VBoxContainer.new()
	doc.add_theme_constant_override("separation", 18)
	bang.add_child(doc)
	chu_bang = _chu(doc, 19, Color(0.9, 0.95, 0.97), thuong)
	nut_quay = Button.new()
	nut_quay.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	nut_quay.pressed.connect(func() -> void: _mo_bang(false))
	GD.lam_dep_nut(nut_quay, 18)
	doc.add_child(nut_quay)
	(cot.get_child(0) as Button).grab_focus.call_deferred()


func _ve_bien() -> void:
	# ống đèn chạy quanh tiêu đề, hở một đoạn cho ra dáng biển cũ
	var ong := PackedVector2Array([Vector2(330, 22), Vector2(50, 22), Vector2(42, 30), Vector2(42, 214), Vector2(50, 222), Vector2(550, 222), Vector2(558, 214), Vector2(558, 126)])
	var re := 0.35 if fmod(gio, 6.4) > 6.2 and fmod(gio * 23.0, 2.0) < 1.0 else 1.0
	bien.draw_polyline(ong, Color(1.0, 0.18, 0.32, 0.18 * re), 11.0, true)
	bien.draw_polyline(ong, Color(1.0, 0.3, 0.42, 0.9 * re), 3.0, true)
	for o: Vector2 in [Vector2(330, 22), Vector2(558, 126)]:
		bien.draw_circle(o, 4.0, Color(0.5, 0.55, 0.6), true, -1.0, true)
	var trang := Vector2(556, 44)
	bien.draw_circle(trang, 19.0, Color(1.0, 0.86, 0.5, 0.95), true, -1.0, true)
	bien.draw_circle(trang + Vector2(9, -5), 17.0, Color(0.006, 0.02, 0.032), true, -1.0, true)
	var nhap := ":" if fmod(gio, 1.0) < 0.5 else " "
	bien.draw_string(dam, Vector2(452, 204), "02%s00" % nhap, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color(1.0, 0.78, 0.32, 0.9))


func _ve_chu() -> void:
	ten_nho.text = tr("2 GIỜ SÁNG")
	cau_dan.text = tr("Đêm nay chạy đủ tiền viện phí cho mẹ.")
	bao_don.text = tr("● 1 đơn mới đang chờ")
	goi_y.text = tr("↑ ↓ chọn   ·   Enter nhận")
	var chu := {"choi": "Chạy tiếp" if vi.da_xem else "Nhận đơn", "lai": "Chạy lại từ đầu", "cach": "Cách chơi",
		"tieng": "Ngôn ngữ: Tiếng Việt", "man": "Toàn màn hình", "thoat": "Nghỉ chạy"}
	var i := 1
	for b: Button in cot.get_children():
		b.text = "#%02d    %s" % [i, tr(chu[b.get_meta("ten")])]
		i += 1
	chu_bang.text = tr("NGOÀI PHỐ\nW ga  ·  S thắng/lùi  ·  A D lái\nSpace bóp còi  ·  Q giữ để ngoái lại\nEnter bỏ qua tới chung cư (không được tiền)\n\nTRONG CHUNG CƯ\nWASD đi  ·  chuột nhìn  ·  Shift chạy\nE gõ cửa / bấm nút  ·  F đặt đồ\n\nR chơi lại  ·  Esc tạm dừng\n\nĐọc kỹ lời dặn của từng đơn.")
	nut_quay.text = tr("Quay lại")
	goi_y.text += "        %s" % tr("Đeo tai nghe để nghe rõ tiếng phố.")
	if the_tin:
		_ve_tin()


func _mo_bang(mo: bool) -> void:
	bang.visible = mo
	the_tin.visible = not mo
	if mo:
		nut_quay.grab_focus()
	else:
		(cot.get_child(0) as Button).grab_focus()


func _choi() -> void:
	if dang_di:
		return
	dang_di = true
	var tw := create_tween()
	tw.tween_property(toi_man, "color:a", 1.0, 0.35)
	tw.tween_callback(get_tree().change_scene_to_file.bind("res://duong.tscn"))


func _lai() -> void:
	vi.xoa()
	_choi()


func _unhandled_input(ev: InputEvent) -> void:
	if ev.is_action_pressed("ui_cancel") and bang.visible:
		_mo_bang(false)


func _process(dt: float) -> void:
	gio += dt
	bien.queue_redraw()
	the_tin.reset_size()                       # cao đúng theo số dòng chữ, đáy đứng yên
	the_tin.position.y = 696.0 - the_tin.size.y
	tin_t -= dt
	if tin_t <= 0.0:
		_doi_tin()
	# chớp trời, sấm theo sau một nhịp
	moi_chop -= dt
	if moi_chop <= 0.0:
		moi_chop = randf_range(14.0, 28.0)
		chop_t = 0.0
		get_tree().create_timer(randf_range(0.5, 1.4)).timeout.connect(func() -> void: GD.tieng(self, "sam", 0.8, randf_range(0.85, 1.1)))
	chop_t += dt
	chop.light_energy = 6.0 if chop_t < 0.09 else (4.0 if chop_t > 0.18 and chop_t < 0.3 else 0.0)
	cam.position = Vector3(-0.55 + sin(gio * 0.23) * 0.16, 1.35 + sin(gio * 0.31) * 0.05, 1.3)
	cam.look_at(Vector3(-0.75, 1.15, -6.0))
	# đèn xa chớp; mỗi lần tối lại, nó nhích tới gần hơn một chút
	var tat := fmod(gio, 7.0) > 6.3 and fmod(gio * 17.0, 2.0) < 1.0
	den_xa.light_energy = 0.15 if tat else 3.5
	var lan := int((gio + 0.4) / 7.0) % 4
	ma.position.z = -10.0 + lan * 1.4
	den_xa.position.z = ma.position.z + 1.0        # đèn theo nó
	den_gan.light_energy = 3.0 if randf() > 0.03 else 1.6
	# đèn ống của tiêu đề lâu lâu rè
	ten_lon.modulate.a = 0.55 if randf() < 0.012 else 1.0
	ten_nho.modulate.a = 0.35 if fmod(gio, 5.3) > 5.05 and randf() < 0.5 else 1.0
