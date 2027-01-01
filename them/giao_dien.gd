extends Node
## Bộ mặt chung của game: "app giao đêm" — phiếu đơn hàng xé răng cưa, xanh đèn ống, vàng tiền, đỏ tem.
## duong.gd gắn nút này vào phố; menu.gd và main.gd mượn các hàm static.

const NEN := Color(0.028, 0.052, 0.068, 0.93)
const LUC := Color(0.36, 0.98, 0.66)
const VANG := Color(1.0, 0.78, 0.32)
const DO := Color(1.0, 0.30, 0.34)
const KEM := Color(0.95, 0.90, 0.78)
const MO := Color(0.56, 0.70, 0.76)
const AM := preload("res://them/am_thanh.gd")
static var _phong := {}

var game: Node3D
var ct: Node
var the: Control                  # phiếu đơn góc trái trên
var the_so: Label
var the_gia: Label
var the_mon: Label
var the_toi: Label
var the_cach: Label
var the_toc: Label
var vien_do: TextureRect          # viền đỏ khi bị bám
var tem: Control
var loi_cu := ""


# ---------------------------------------------------------------- đồ dùng chung
static func font(dam: bool) -> SystemFont:
	# giữ lại dùng chung: phông tạm bị giải phóng ngay sau lệnh vẽ thì chữ thành ô vuông đặc
	if not _phong.has(dam):
		var f := SystemFont.new()
		f.font_names = PackedStringArray(["Segoe UI Black", "Arial Black", "Arial"] if dam else ["Segoe UI Semibold", "Segoe UI", "Arial"])
		f.font_weight = 900 if dam else 600
		_phong[dam] = f
	return _phong[dam]


## quầng sáng tròn cho vật liệu CỘNG sáng: độ sáng nằm trong màu (không dựa vào alpha,
## vì sau khi rời cảnh phố thì alpha bị bỏ qua, quầng thành ô vuông)
static func quang_tron() -> GradientTexture2D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.12, 0.45, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1), Color(0.6, 0.6, 0.6), Color(0.14, 0.14, 0.14), Color(0, 0, 0)])
	var t := GradientTexture2D.new()
	t.gradient = g
	t.width = 64
	t.height = 64
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	return t


## hạt nhỏ trôi bằng shader. ds = các điểm gốc; len = độ cao bay lên trong một vòng, lac = đảo qua lại
static func hat(ds: PackedVector3Array, mau: Color, co: float, len_: float, lac: float, vong: float) -> MultiMeshInstance3D:
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
uniform vec4 mau : source_color;
uniform float len_;
uniform float lac;
uniform float vong;
void vertex() {
	float r = fract(float(INSTANCE_ID) * 0.6180339);
	float p = fract(TIME / vong + r);
	vec3 o = MODEL_MATRIX[3].xyz + INSTANCE_CUSTOM.xyz;
	o.y += p * len_;
	o.x += sin(TIME * 0.7 + r * 40.0) * lac;
	o.z += cos(TIME * 0.5 + r * 23.0) * lac;
	float s = min(p * 6.0, 1.0) * (1.0 - p);
	vec4 v = VIEW_MATRIX * vec4(o, 1.0);
	v.xy += VERTEX.xy * s * 1.4;
	POSITION = PROJECTION_MATRIX * v;
}
void fragment() {
	ALBEDO = mau.rgb;
	ALPHA = mau.a;
}
"""
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("mau", mau)
	m.set_shader_parameter("len_", len_)
	m.set_shader_parameter("lac", lac)
	m.set_shader_parameter("vong", vong)
	var q := QuadMesh.new()
	q.size = Vector2(co, co)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = ds.size()
	var hop_ := AABB(ds[0], Vector3.ZERO)
	for i in ds.size():
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_custom_data(i, Color(ds[i].x, ds[i].y, ds[i].z))
		hop_ = hop_.expand(ds[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = m
	mi.custom_aabb = hop_.grow(len_ + lac + 0.2)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


static func hop(mau: Color, vien := Color(0, 0, 0, 0), bo := 8, day := 1, le := 12) -> StyleBoxFlat:
	var k := StyleBoxFlat.new()
	k.bg_color = mau
	k.border_color = vien
	k.set_border_width_all(day)
	k.set_corner_radius_all(bo)
	k.set_content_margin_all(le)
	k.shadow_color = Color(0, 0, 0, 0.35)
	k.shadow_size = 6
	return k


static func chu(cha: Node, co: int, mau: Color, dam := false) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", font(dam))
	l.add_theme_font_size_override("font_size", co)
	l.add_theme_color_override("font_color", mau)
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	if cha:
		cha.add_child(l)
	return l


## nền dải mờ hai đầu cho phụ đề: đậm ở giữa, tan dần hai bên
static func dai_mo(dam := 0.78) -> StyleBoxTexture:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.22, 0.78, 1.0])
	g.colors = PackedColorArray([Color(0, 0.01, 0.02, 0), Color(0, 0.01, 0.02, dam), Color(0, 0.01, 0.02, dam), Color(0, 0.01, 0.02, 0)])
	var t := GradientTexture2D.new()
	t.gradient = g
	t.width = 128
	t.height = 4
	var k := StyleBoxTexture.new()
	k.texture = t
	k.content_margin_left = 40
	k.content_margin_right = 40
	k.content_margin_top = 7
	k.content_margin_bottom = 9
	return k


## tối bốn góc (hoặc viền màu)
static func vien_toi(mau: Color, tu := 0.55) -> TextureRect:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([tu, 1.0])
	g.colors = PackedColorArray([Color(mau, 0.0), mau])
	var t := GradientTexture2D.new()
	t.gradient = g
	t.width = 160
	t.height = 90
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.08, 0.92)
	var r := TextureRect.new()
	r.texture = t
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


## tờ phiếu in nhiệt: mép dưới xé răng cưa
static func ve_phieu(c: CanvasItem, co: Vector2, mau: Color, mep: Color) -> void:
	var da := PackedVector2Array([Vector2(0, 0), Vector2(co.x, 0), Vector2(co.x, co.y - 7)])
	var so := int(co.x / 14.0)
	var b := co.x / so
	for i in so:
		da.append(Vector2(co.x - (i + 0.5) * b, co.y))
		da.append(Vector2(co.x - (i + 1) * b, co.y - 7))
	var bong := PackedVector2Array()
	for p in da:
		bong.append(p + Vector2(3, 5))
	c.draw_colored_polygon(bong, Color(0, 0, 0, 0.3))
	c.draw_colored_polygon(da, mau)
	c.draw_rect(Rect2(0, 0, co.x, 4), mep)


static func gach_dut(c: CanvasItem, y: float, rong: float, mau: Color) -> void:
	c.draw_dashed_line(Vector2(10, y), Vector2(rong - 10, y), mau, 1.0, 6.0)


## con dấu đỏ nghiêng
static func ve_dau(c: CanvasItem, tam: Vector2, s: String, mau: Color, co := 30) -> void:
	var f := font(true)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, co).x + 44.0
	c.draw_set_transform(tam, -0.16)
	c.draw_rect(Rect2(-w / 2, -co, w, co * 2.0), Color(mau, 0.85), false, 4.0)
	c.draw_rect(Rect2(-w / 2 + 7, -co + 7, w - 14, co * 2.0 - 14), Color(mau, 0.55), false, 1.5)
	c.draw_string(f, Vector2(-w / 2 + 22, co * 0.36), s, HORIZONTAL_ALIGNMENT_LEFT, -1, co, Color(mau, 0.9))
	c.draw_set_transform(Vector2.ZERO)


## khung các màn chữ: hai vạch đèn ống, bốn góc ngắm
static func ve_khung(c: CanvasItem, r: Rect2, mau: Color) -> void:
	c.draw_rect(r, Color(0.02, 0.04, 0.055, 0.72))
	c.draw_rect(r, Color(mau, 0.22), false, 1.0)
	var d := 30.0
	for g: Array in [[r.position, Vector2(1, 1)], [Vector2(r.end.x, r.position.y), Vector2(-1, 1)],
			[r.end, Vector2(-1, -1)], [Vector2(r.position.x, r.end.y), Vector2(1, -1)]]:
		var o: Vector2 = g[0]
		var h: Vector2 = g[1]
		c.draw_line(o, o + Vector2(d * h.x, 0), mau, 3.0)
		c.draw_line(o, o + Vector2(0, d * h.y), mau, 3.0)
	for i in 3:                                                  # mã vạch nhỏ trên đầu phiếu
		for k in 14:
			if (k * 7 + i * 3) % 5 != 0:
				c.draw_rect(Rect2(r.get_center().x - 63 + (i * 14 + k) * 3.0, r.position.y + 14, 1.0 + (k * i + k) % 2, 14), Color(mau, 0.5))


static func tieng(cha: Node, ten: String, to := 1.0, cao := 1.0) -> void:
	var p := AudioStreamPlayer.new()
	p.process_mode = Node.PROCESS_MODE_ALWAYS
	p.stream = AM.nap(ten)
	p.volume_linear = to
	p.pitch_scale = cao
	cha.add_child(p)
	p.finished.connect(p.queue_free)
	p.play()


static func lam_dep_nut(b: Button, co := 22) -> void:
	b.add_theme_font_override("font", font(true))
	b.add_theme_font_size_override("font_size", co)
	b.add_theme_color_override("font_color", Color(0.8, 0.9, 0.92))
	for k in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(k, Color(0.03, 0.08, 0.06))
	var thuong := hop(Color(0.04, 0.08, 0.1, 0.94), Color(LUC, 0.35), 6, 1, 10)
	var chon := hop(Color(LUC, 0.96), VANG, 6, 0, 10)
	chon.border_width_left = 10
	b.add_theme_stylebox_override("normal", thuong)
	for k in ["hover", "pressed", "focus", "hover_pressed"]:
		b.add_theme_stylebox_override(k, chon)
	b.mouse_entered.connect(b.grab_focus)
	b.focus_entered.connect(func() -> void: tieng(b, "ui_chon", 0.5))


## thanh tiền, màn cốt truyện và bảng tạm dừng nằm trong autoload: trang trí một lần lúc chạy
static func lam_dep_cot_truyen(v: Node) -> void:
	if v == null or v.has_meta("dep"):
		return
	v.set_meta("dep", true)
	var dam := font(true)
	# thanh tiền viện phí
	var nen := hop(NEN, Color(VANG, 0.35), 10, 1, 9)
	nen.border_width_top = 3
	v.hop.add_theme_stylebox_override("panel", nen)
	v.chu_tien.add_theme_font_override("font", dam)
	v.chu_tien.add_theme_font_size_override("font_size", 15)
	v.chu_tien.add_theme_color_override("font_color", KEM)
	var ranh := hop(Color(0.09, 0.13, 0.16), Color(1, 1, 1, 0.08), 5, 1, 0)
	ranh.shadow_size = 0
	var day := hop(VANG, Color(1.0, 0.95, 0.7), 5, 0, 0)
	day.border_width_top = 3
	day.shadow_color = Color(VANG, 0.35)
	day.shadow_size = 4
	v.thanh.custom_minimum_size = Vector2(382, 12)
	v.thanh.add_theme_stylebox_override("background", ranh)
	v.thanh.add_theme_stylebox_override("fill", day)
	var thanh: ProgressBar = v.thanh
	thanh.draw.connect(func() -> void:                       # vạch mốc mỗi 5 triệu
		for i in [1, 2, 3]:
			var x: float = thanh.size.x * i / 4.0
			thanh.draw_line(Vector2(x, 1), Vector2(x, thanh.size.y - 1), Color(0, 0, 0, 0.6), 2.0))
	v.chu_bao.add_theme_font_override("font", dam)
	v.chu_bao.add_theme_font_size_override("font_size", 21)
	# màn cốt truyện / hết đêm
	v.man.color = Color(0.006, 0.014, 0.022, 0.975)
	var khung := Control.new()
	khung.set_anchors_preset(Control.PRESET_FULL_RECT)
	khung.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.man.add_child(khung)
	v.man.move_child(khung, 0)
	v.man.add_child(vien_toi(Color(0, 0, 0, 0.85), 0.35))
	v.man.move_child(v.man.get_child(-1), 0)
	khung.draw.connect(func() -> void:
		ve_khung(khung, Rect2(250, 30, 780, 660), LUC))
	v.chu_man.add_theme_font_override("font", font(false))
	v.chu_man.add_theme_font_size_override("font_size", 24)
	v.chu_man.add_theme_color_override("font_color", KEM)
	v.chu_man.add_theme_constant_override("line_spacing", 2)
	v.man.visibility_changed.connect(func() -> void:
		if not v.man.visible:
			return
		v.man.modulate.a = 0.0
		v.man.create_tween().tween_property(v.man, "modulate:a", 1.0, 0.35)
		tieng(v, "tin_nhan", 0.8))
	# tạm dừng
	var td: Control = v.tam_dung
	var sau := Control.new()
	sau.set_anchors_preset(Control.PRESET_FULL_RECT)
	sau.mouse_filter = Control.MOUSE_FILTER_IGNORE
	td.add_child(sau)
	td.move_child(sau, 0)
	sau.draw.connect(func() -> void:
		ve_khung(sau, Rect2(400, 140, 480, 380), LUC))
	var tieu := chu(td, 34, KEM, true)
	tieu.position = Vector2(400, 184)
	tieu.size = Vector2(480, 44)
	tieu.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for b: Button in v.nut_dung:
		lam_dep_nut(b)
	td.visibility_changed.connect(func() -> void:
		tieu.text = v.tr("Tạm dừng").to_upper()
		if td.visible:
			tieng(v, "ui_nhan", 0.7, 0.8))
	# tiền vào, tiền ra: kêu theo dòng báo
	var bao: Label = v.chu_bao
	var cu := [""]
	bao.draw.connect(func() -> void:
		if bao.text != cu[0]:
			cu[0] = bao.text
			if bao.text.begins_with("+"):
				tieng(v, "tien", 0.8)
			elif bao.text.begins_with("-"):
				tieng(v, "phat", 0.7))


# ---------------------------------------------------------------- HUD ngoài phố
func _ready() -> void:
	if game == null:
		return
	ct = get_node_or_null("/root/CotTruyen")
	lam_dep_cot_truyen(ct)
	var ui: CanvasLayer = game.chu_loi.get_parent()
	# tối góc + viền đỏ, nằm dưới mọi thứ
	var toi := vien_toi(Color(0, 0.008, 0.02, 0.55), 0.6)
	ui.add_child(toi)
	ui.move_child(toi, 0)
	vien_do = vien_toi(Color(0.75, 0.0, 0.02, 0.8), 0.42)
	vien_do.visible = false
	ui.add_child(vien_do)
	ui.move_child(vien_do, 1)
	_dung_the(ui)
	# phụ đề
	game.chu_loi.add_theme_stylebox_override("normal", dai_mo())
	game.chu_loi.add_theme_font_override("font", font(false))
	game.chu_loi.add_theme_font_size_override("font_size", 21)
	game.chu_loi.add_theme_color_override("font_color", KEM)
	game.chu_loi.add_theme_constant_override("outline_size", 5)
	game.chu_loi.offset_left = 290
	game.chu_loi.offset_right = -290
	game.chu_loi.offset_top = 132
	# màn thua / tới nơi
	game.chu_man.add_theme_font_override("font", font(false))
	game.chu_man.add_theme_font_size_override("font_size", 27)
	game.chu_man.add_theme_color_override("font_color", KEM)
	tem = Control.new()
	tem.set_anchors_preset(Control.PRESET_FULL_RECT)
	tem.mouse_filter = Control.MOUSE_FILTER_IGNORE
	game.man.add_child(tem)
	game.man.move_child(tem, 0)
	tem.draw.connect(_ve_tem)
	_giay_dan()


func _dung_the(ui: CanvasLayer) -> void:
	the = MarginContainer.new()
	the.position = Vector2(18, 16)
	the.custom_minimum_size = Vector2(300, 0)
	for k in ["margin_left", "margin_right"]:
		the.add_theme_constant_override(k, 14)
	the.add_theme_constant_override("margin_top", 12)
	the.add_theme_constant_override("margin_bottom", 17)
	ui.add_child(the)
	ui.move_child(the, 2)
	var cot := VBoxContainer.new()
	cot.add_theme_constant_override("separation", 4)
	the.add_child(cot)
	var dau := HBoxContainer.new()
	cot.add_child(dau)
	the_so = chu(dau, 13, LUC, true)
	the_so.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	the_gia = chu(dau, 14, VANG, true)
	the_mon = chu(cot, 18, KEM, true)
	the_mon.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	the_mon.custom_minimum_size.x = 272
	var hang := HBoxContainer.new()
	hang.add_theme_constant_override("separation", 7)
	cot.add_child(hang)
	var ghim := Control.new()                               # ghim đỏ chỗ giao
	ghim.custom_minimum_size = Vector2(12, 20)
	ghim.draw.connect(func() -> void:
		ghim.draw_circle(Vector2(6, 8), 5.5, DO, true, -1.0, true)
		ghim.draw_colored_polygon(PackedVector2Array([Vector2(1.4, 11), Vector2(10.6, 11), Vector2(6, 19)]), DO)
		ghim.draw_circle(Vector2(6, 8), 2.0, KEM, true, -1.0, true))
	hang.add_child(ghim)
	the_toi = chu(hang, 13, MO)
	the_toi.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	the_toi.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var cach := Control.new()
	cach.custom_minimum_size = Vector2(0, 7)
	cot.add_child(cach)
	var cuoi := HBoxContainer.new()
	cot.add_child(cuoi)
	the_cach = chu(cuoi, 27, LUC, true)
	the_cach.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	the_toc = chu(cuoi, 15, MO, true)
	the_toc.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	the.draw.connect(func() -> void:
		ve_phieu(the, the.size, NEN, LUC)
		gach_dut(the, cach.position.y + cot.position.y + 4, the.size.x, Color(MO, 0.45)))


# tờ giấy dặn thêm của don_ma: giấy vàng dán băng keo
func _giay_dan() -> void:
	for n in game.phan:
		var p: Variant = n.get("hop_dan")
		if p is PanelContainer:
			var k := hop(Color(0.93, 0.85, 0.62, 0.97), Color(0.55, 0.4, 0.2, 0.5), 2, 1, 12)
			k.content_margin_top = 17
			p.add_theme_stylebox_override("panel", k)
			var c: Label = n.get("chu_dan")
			if c:
				c.add_theme_font_override("font", font(false))
				c.add_theme_font_size_override("font_size", 13)
				c.add_theme_color_override("font_color", Color(0.17, 0.11, 0.05))
				c.add_theme_constant_override("outline_size", 0)
				c.add_theme_constant_override("shadow_offset_x", 0)
				c.add_theme_constant_override("shadow_offset_y", 0)
				c.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
			p.draw.connect(func() -> void:
				p.draw_set_transform(Vector2(p.size.x / 2, 1), -0.05)
				p.draw_rect(Rect2(-34, -9, 68, 18), Color(DO, 0.72))
				p.draw_set_transform(Vector2.ZERO))
			p.queue_redraw()


func _ve_tem() -> void:
	if game.trang_thai == "het":
		ve_khung(tem, Rect2(230, 130, 820, 460), DO)
		ve_dau(tem, Vector2(915, 180), tr("HOÀN ĐƠN"), DO, 28)
	elif game.trang_thai == "toi":
		ve_khung(tem, Rect2(300, 210, 680, 300), LUC)


func _dat(l: Label, s: String) -> void:
	if l.text != s:
		l.text = s
		the.size = Vector2.ZERO          # co lại theo chữ
		the.queue_redraw()


func _process(_dt: float) -> void:
	if game == null:
		return
	var goc: Control = game.chu_don.get_parent()
	goc.modulate.a = 0.0                  # khung chữ trơn của duong.gd: thay bằng phiếu
	var chay: bool = game.trang_thai == "chay"
	the.visible = chay
	if chay:
		var k: int = game.da_giao
		var d: Array = game.DON[k]
		var dich: Vector3 = d[2]
		_dat(the_so, tr("ĐƠN %d/4") % (k + 1))
		_dat(the_gia, _gia(k))
		_dat(the_mon, tr(d[0]))
		_dat(the_toi, tr(d[1]))
		_dat(the_cach, "%d m" % int(Vector2(dich.x - game.vi_tri.x, dich.z - game.vi_tri.z).length()))
		_dat(the_toc, "%d km/h" % int(absf(game.v) * 3.6))
	var s: String = game.chu_loi.text
	game.chu_loi.visible = s != ""
	if s != loi_cu:
		loi_cu = s
		game.chu_loi.size = Vector2(game.chu_loi.size.x, 0)
	# viền đỏ đập theo tim khi có thứ bám theo
	var bam: bool = chay and game.su_kien != ""
	vien_do.visible = bam
	if bam:
		var nhip := pow(absf(sin(game.gio * (4.6 if game.su_kien == "ruot" else 2.8))), 6.0)
		vien_do.modulate.a = (0.35 if game.su_kien == "ruot" else 0.18) + nhip * 0.4
	if game.man.color.a > 0.01:
		tem.modulate.a = clampf(game.man.color.a * 1.1, 0.0, 1.0)
		tem.queue_redraw()


func _gia(k: int) -> String:
	if ct == null:
		return ""
	var ds: Variant = ct.get("dem_don")
	if k >= 3:
		var h: Dictionary = ct.get_script().get_script_constant_map()
		return "+" + ct.dong(h.TRA[k]) if h.has("TRA") else ""
	if ds is Array and k < ds.size() and ResourceLoader.exists("res://them/don_hang.gd"):
		var bang: Dictionary = load("res://them/don_hang.gd").get_script_constant_map()
		if bang.has("TRA"):
			return "+" + ct.dong(bang.TRA[ds[k][0]])
	return ""
