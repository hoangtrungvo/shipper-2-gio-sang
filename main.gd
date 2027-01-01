extends Node3D
## Shipper 2 Giờ Sáng — đơn phòng 704.
## WASD đi · chuột nhìn · Shift chạy · E gõ cửa / bấm thang · F đặt đồ · R chơi lại · Esc thả chuột.

const CUA := Vector3(1.05, 1.15, -4.0)
const NUT := Vector3(0.8, 1.15, 2.1)
const TOC_MA := 1.35            # mét/giây
const TOC_13 := 0.95            # ở tầng 13 nó bò chậm hơn, còn nút đóng cửa thì liệt
const DONG := Vector3(0.69, 1.15, 2.6)     # nút đóng cửa trong buồng thang
const GUONG := Vector3(0, 1.38, 3.47)
const GUONG_CO := Vector2(1.1, 1.45)
const SO_NHAN := 5              # số lần bấm thì cửa mới chịu đóng

const AM := preload("res://them/am_thanh.gd")
const GD := preload("res://them/giao_dien.gd")

static var don_dau := 1         # R chơi lại đúng đơn đang dở

var so_thang: Label3D
var nhan_cua := 0
var nhan_cho := 0.0
var soi := 0.0                  # đã nhìn gương bao lâu
var guong_vp: SubViewport
var guong_cam: Camera3D
var ma_guong: Node3D
var den_13: Array[OmniLight3D] = []
var bien_13: Node3D
var env: Environment
var sao_704 := ""

var trang_thai := "giao"        # giao, hien, ruot, thang, xuong, tang13, bat, het
var vi_tri := Vector3(0, 0, 1.4)
var quay := 0.0
var ngang := -0.05
var so_go := 0
var da_dat := false
var t := 0.0                    # đồng hồ của trạng thái đang chạy
var gio := 0.0
var cua_mo := 0.0               # 0 đóng, 1 mở
var goi_thang := -1.0           # giây còn lại để thang tới, -1 = chưa gọi
var di_thu := Vector2.ZERO      # cho bài tự chơi
var chay_thu := false

var cam: Camera3D
var ma: Node3D
var anim: AnimationPlayer
var toc: Node3D
var toc_bo: Node3D
var xuong: Skeleton3D
var den: Array[OmniLight3D] = []
var bong: Array = []
var canh_thang: Array[MeshInstance3D] = []
var nut: MeshInstance3D
var goi_do: Node3D
var chu_don: Label
var chu_nhac: Label
var chu_loi: Label
var man: ColorRect
var chu_man: Label
var loi_con := 0.0
var tieng: Dictionary = {}
var buoc_chan := 0.0
var am_lap := {}                # tên -> trình phát tiếng nền
var cua_cu := 0.0
var cua_huong := 0.0
var cho_xa := 9.0
var quang: Array[MeshInstance3D] = []      # quầng sáng quanh ống đèn
var vien_do: TextureRect
var tem: Control
var the_don: PanelContainer
var chop_cho := 7.0                        # chớp ngoài cửa sổ cuối hành lang
var chop_t := 9.0
var den_so: OmniLight3D


func _vl(mau: Color, nham := 0.6, kim := 0.0, sang := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = mau
	m.roughness = nham
	m.metallic = kim
	if sang > 0.0:
		m.emission_enabled = true
		m.emission = mau
		m.emission_energy_multiplier = sang
	return m


func _hop(co: Vector3, o: Vector3, vl: Material, cha: Node = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = co
	mi.mesh = b
	mi.material_override = vl
	mi.position = o
	(cha if cha else self).add_child(mi)
	return mi


func _den(o: Vector3, mau: Color, nang: float, tam: float, bong_ := false) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = o
	l.light_color = mau
	l.light_energy = nang
	l.omni_range = tam
	l.shadow_enabled = bong_
	add_child(l)
	return l


func keu(ten: String, cao := 1.0) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = tieng[ten]
	p.pitch_scale = cao
	add_child(p)
	p.finished.connect(p.queue_free)
	p.play()


func _ready() -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color.BLACK
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.5, 0.6, 0.65)
	e.ambient_light_energy = 0.10
	e.fog_enabled = true
	e.fog_light_color = Color(0.02, 0.035, 0.035)
	e.fog_density = 0.045
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env = e
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	add_child((load("res://mo_hinh/hanh_lang.glb") as PackedScene).instantiate())
	var i := 0
	for z in [-1.5, -5.0, -8.6]:
		bong.append(find_child("ong_den_%d" % i, true, false))
		den.append(_den(Vector3(0, 2.45, z), Color(0.80, 0.93, 0.80), 0.5, 5.0, z > -6.0))
		quang.append(_quang(Vector3(0, 2.42, z), 0.95, Color(0.75, 0.95, 0.8, 0.42)))
		i += 1
	_quang(Vector3(0.85, 1.6, -2.35), 0.5, Color(1.0, 0.2, 0.08, 0.5))       # đèn bàn thờ
	_quang(Vector3(-0.75, 0.5, -4.75), 0.65, Color(1.0, 0.5, 0.12, 0.5))     # lò than
	_den(Vector3(0.85, 1.6, -2.35), Color(1.0, 0.18, 0.08), 0.9, 2.2)
	_den(Vector3(-0.75, 0.55, -4.75), Color(1.0, 0.45, 0.12), 0.5, 1.6)
	den_so = _den(Vector3(0, 1.9, -10.0), Color(0.35, 0.55, 0.85), 0.6, 2.5)
	_dung_thang()
	_chi_tiet_thang()
	_bui()
	goi_do = Node3D.new()
	add_child(goi_do)
	goi_do.position = Vector3(0.88, 0, -3.85)
	goi_do.visible = false
	_hop(Vector3(0.22, 0.2, 0.26), Vector3(0, 0.1, 0), _vl(Color(0.75, 0.72, 0.62), 0.8), goi_do)
	_hop(Vector3(0.23, 0.06, 0.27), Vector3(0, 0.1, 0), _vl(Color(0.7, 0.1, 0.06), 0.6), goi_do)
	cam = Camera3D.new()
	add_child(cam)
	cam.fov = 65
	cam.near = 0.04
	var pin := SpotLight3D.new()
	pin.spot_range = 8.0
	pin.spot_angle = 26.0
	pin.light_energy = 1.1
	pin.light_color = Color(1.0, 0.93, 0.82)
	cam.add_child(pin)
	ma = (load("res://mo_hinh/ma_bo.glb") as PackedScene).instantiate()
	add_child(ma)
	anim = ma.find_child("AnimationPlayer", true, false)
	toc = ma.find_child("toc", true, false)
	toc_bo = ma.find_child("toc_bo", true, false)
	xuong = ma.find_child("Skeleton3D", true, false)
	for ten in ["dung", "bo"]:
		anim.get_animation(ten).loop_mode = Animation.LOOP_LINEAR
	ma.visible = false
	dang(false)
	_dung_am()
	_dung_ui()
	_dung_13()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	loi(tr("Đơn cuối đêm. Phòng 704, tầng 7."), 4.0)
	if don_dau == 2:
		vi_tri = Vector3(0, 0, 2.95)
		quay = PI
		da_dat = true
		goi_do.visible = true
		sao_704 = "★★★★★"
		_xuong_thang()


func _dung_thang() -> void:
	var tuong := _vl(Color(0.17, 0.22, 0.2), 0.8)
	var thep := _vl(Color(0.30, 0.33, 0.33), 0.72, 0.45)
	var xuoc := NoiseTexture2D.new()                       # thép xước dọc, ố tay
	var n := FastNoiseLite.new()
	n.frequency = 0.02
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(0.45, 0.42, 0.36), Color(1, 1, 1)])
	xuoc.noise = n
	xuoc.color_ramp = g
	thep.albedo_texture = xuoc
	thep.uv1_scale = Vector3(6, 0.6, 1)
	for x in [-0.86, 0.86]:
		_hop(Vector3(0.52, 2.85, 0.12), Vector3(x, 1.42, 2.26), tuong)
		_hop(Vector3(0.06, 2.2, 0.16), Vector3(x * 0.71, 1.1, 2.26), thep)
	_hop(Vector3(1.22, 0.7, 0.12), Vector3(0, 2.52, 2.26), tuong)
	for x in [-0.3, 0.3]:
		canh_thang.append(_hop(Vector3(0.6, 2.17, 0.035), Vector3(x, 1.085, 2.3), thep))
		for y in [0.3, 1.05, 1.8]:                             # gân dập trên cánh cửa
			_hop(Vector3(0.44, 0.03, 0.01), Vector3(0, y - 1.085, -0.022), tuong, canh_thang[-1])
		_hop(Vector3(0.012, 2.17, 0.012), Vector3(-signf(x) * 0.294, 0, -0.022), _vl(Color.BLACK), canh_thang[-1])
	var so := Label3D.new()
	so.text = "▲ 7"
	so.font_size = 64
	so.pixel_size = 0.0022
	so.modulate = Color(1.0, 0.25, 0.15)
	so.position = Vector3(0, 2.34, 2.19)
	so.rotation.y = PI
	add_child(so)
	_hop(Vector3(1.5, 0.08, 1.2), Vector3(0, -0.04, 2.95), _vl(Color(0.1, 0.1, 0.1), 0.5))
	_hop(Vector3(1.5, 0.08, 1.2), Vector3(0, 2.4, 2.95), tuong)
	_hop(Vector3(1.5, 2.4, 0.08), Vector3(0, 1.2, 3.52), thep)
	for x in [-0.74, 0.74]:
		_hop(Vector3(0.08, 2.4, 1.2), Vector3(x, 1.2, 2.95), thep)
	_den(Vector3(0, 2.2, 2.9), Color(1.0, 0.9, 0.7), 0.5, 1.8)
	nut = _hop(Vector3(0.07, 0.11, 0.03), NUT, _vl(Color(0.9, 0.65, 0.2), 0.4, 0.0, 0.6))
	so_thang = so
	# bảng nút trong buồng: có G và 1..7, không hề có 13
	_hop(Vector3(0.02, 0.62, 0.24), Vector3(0.69, 1.3, 2.6), _vl(Color(0.08, 0.08, 0.08), 0.5))
	var so_nut := ["6", "7", "4", "5", "2", "3", "G", "1"]
	for i in so_nut.size():
		var o := Vector3(0.675, 1.55 - (i / 2) * 0.08, 2.55 + (i % 2) * 0.1)
		_hop(Vector3(0.012, 0.055, 0.055), o, thep)
		_chu3(so_nut[i], o + Vector3(-0.009, 0, 0), 40, 0.0009, Color(1, 0.85, 0.5), -PI / 2)
	_hop(Vector3(0.015, 0.07, 0.12), DONG, _vl(Color(0.75, 0.12, 0.08), 0.4, 0.0, 0.7))
	_chu3("▶◀", DONG + Vector3(-0.011, 0, 0), 48, 0.001, Color.WHITE, -PI / 2)
	# gương trên vách trong: một khung hình phụ dựng lại ảnh phản chiếu
	guong_vp = SubViewport.new()
	guong_vp.size = Vector2i(275, 362)
	guong_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(guong_vp)
	guong_cam = Camera3D.new()
	guong_vp.add_child(guong_cam)
	var mat_guong := StandardMaterial3D.new()
	mat_guong.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat_guong.albedo_texture = guong_vp.get_texture()
	mat_guong.albedo_color = Color(0.72, 0.8, 0.78)
	mat_guong.uv1_scale = Vector3(-1, 1, 1)
	mat_guong.uv1_offset = Vector3(1, 0, 0)
	var q := QuadMesh.new()
	q.size = GUONG_CO
	var tam := MeshInstance3D.new()
	tam.mesh = q
	tam.material_override = mat_guong
	tam.position = GUONG
	tam.rotation.y = PI
	add_child(tam)


func _chu3(s_: String, o: Vector3, co: int, px: float, mau: Color, xoay: float, cha: Node = null) -> Label3D:
	var l := Label3D.new()
	l.text = s_
	l.font_size = co
	l.pixel_size = px
	l.modulate = mau
	l.position = o
	l.rotation.y = xoay
	(cha if cha else self).add_child(l)
	return l


func _dung_13() -> void:
	bien_13 = Node3D.new()
	add_child(bien_13)
	bien_13.visible = false
	_hop(Vector3(1.6, 0.34, 0.02), Vector3(0, 2.55, -10.36), _vl(Color(0.03, 0.02, 0.02), 0.9), bien_13)
	_chu3(tr("TẦNG 13"), Vector3(0, 2.55, -10.34), 96, 0.0025, Color(0.9, 0.08, 0.05), 0.0, bien_13)
	for z in [-9.2, -4.6, -0.6]:
		var l := _den(Vector3(0, 2.2, z), Color(0.9, 0.07, 0.04), 0.0, 4.0)
		den_13.append(l)
	# con ma chỉ có trong gương (lớp hiển thị 2, mắt mình không thấy)
	ma_guong = (load("res://mo_hinh/ma_bo.glb") as PackedScene).instantiate()
	add_child(ma_guong)
	ma_guong.find_child("toc_bo", true, false).visible = false
	for mi in ma_guong.find_children("*", "MeshInstance3D", true, false):
		mi.layers = 2
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var a: AnimationPlayer = ma_guong.find_child("AnimationPlayer", true, false)
	a.play("dung")
	ma_guong.visible = false
	cam.cull_mask = 0xFFFFF & ~2


func _cap_nhat_guong() -> void:
	var trong := vi_tri.z > 2.15 and trang_thai != "het"
	guong_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if trong else SubViewport.UPDATE_DISABLED
	if not trong:
		return
	var c := cam.position
	var xa := maxf(GUONG.z - c.z, 0.05)
	guong_cam.position = Vector3(c.x, c.y, GUONG.z + xa)
	guong_cam.set_frustum(GUONG_CO.y, Vector2(GUONG.x - c.x, GUONG.y - c.y), xa, 40.0)


func dang_soi() -> bool:
	var h := -cam.basis.z
	if h.z <= 0.05 or vi_tri.z <= 2.15:
		return false
	var p := cam.position + h * ((GUONG.z - cam.position.z) / h.z)
	return absf(p.x - GUONG.x) < GUONG_CO.x * 0.45 and absf(p.y - GUONG.y) < GUONG_CO.y * 0.45


# ---------- trau chuốt hình ----------
func _quang(o: Vector3, co: float, mau: Color) -> MeshInstance3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_texture = GD.quang_tron()
	m.albedo_color = Color(mau.r * mau.a, mau.g * mau.a, mau.b * mau.a)
	m.disable_fog = true
	var q := QuadMesh.new()
	q.size = Vector2.ONE * co
	var mi := MeshInstance3D.new()
	mi.mesh = q
	mi.material_override = m
	mi.position = o
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


# khung inox, hộp số tầng, bảng gọi thang, tay vịn, trần đèn trong buồng
func _chi_tiet_thang() -> void:
	var inox := _vl(Color(0.46, 0.5, 0.5), 0.35, 0.75)
	var den_ := _vl(Color(0.035, 0.035, 0.04), 0.4, 0.3)
	for x: float in [-0.64, 0.64]:
		_hop(Vector3(0.08, 2.28, 0.035), Vector3(x, 1.14, 2.185), inox)
	_hop(Vector3(1.36, 0.085, 0.035), Vector3(0, 2.235, 2.185), inox)
	_hop(Vector3(1.22, 0.012, 0.16), Vector3(0, 0.006, 2.24), inox)          # ngưỡng cửa
	for x: float in [-0.5, -0.1, 0.1, 0.5]:
		_hop(Vector3(0.012, 0.004, 0.16), Vector3(x, 0.014, 2.24), den_)
	_hop(Vector3(0.46, 0.2, 0.012), Vector3(0, 2.36, 2.195), inox)           # hộp số tầng
	_hop(Vector3(0.41, 0.155, 0.006), Vector3(0, 2.36, 2.187), den_)
	so_thang.position = Vector3(0, 2.36, 2.18)
	so_thang.pixel_size = 0.0019
	_hop(Vector3(0.17, 0.34, 0.012), NUT + Vector3(0, 0.02, 0.048), inox)    # bảng gọi thang
	nut.visible = false
	for y: Array in [[0.07, "▲", 0.85], [-0.07, "▼", 0.12]]:
		var tru := CylinderMesh.new()
		tru.top_radius = 0.034
		tru.bottom_radius = 0.034
		tru.height = 0.02
		var mi := MeshInstance3D.new()
		mi.mesh = tru
		mi.material_override = _vl(Color(0.95, 0.66, 0.2), 0.3, 0.2, y[2])
		mi.position = NUT + Vector3(0, y[0], 0.035)
		mi.rotation.x = PI / 2
		add_child(mi)
		_chu3(y[1], NUT + Vector3(0, y[0], 0.022), 44, 0.0008, Color(0.1, 0.07, 0.02), PI)
	for x: float in [-0.68, 0.68]:                                           # tay vịn
		_hop(Vector3(0.035, 0.035, 0.9), Vector3(x, 0.92, 2.98), inox)
	_hop(Vector3(1.4, 0.035, 0.035), Vector3(0, 0.92, 3.45), inox)
	_hop(Vector3(0.62, 0.015, 0.4), Vector3(0, 2.352, 2.9), _vl(Color(1.0, 0.93, 0.74), 0.5, 0.0, 0.9))
	_quang(Vector3(0, 2.3, 2.9), 0.8, Color(1.0, 0.88, 0.6, 0.3))


# bụi lơ lửng trong hành lang, bắt sáng đèn pin
func _bui() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var ds := PackedVector3Array()
	for i in 70:
		ds.append(Vector3(rng.randf_range(-0.75, 0.75), rng.randf_range(0.1, 2.1), rng.randf_range(-9.3, 1.7)))
	add_child(GD.hat(ds, Color(0.9, 0.86, 0.72, 0.4), 0.008, 0.25, 0.08, 14.0))


# ---------- âm thanh ----------
func _dung_am() -> void:
	AM.chan_vo()
	tieng = {"go": AM.tron("go", 2), "buoc": AM.tron("buoc", 4), "lach": AM.tron("cao", 4),
		"ting": AM.nap("ting_thang"), "tach": AM.nap("tach"), "ru": AM.nap("ru")}
	for ten in ["het", "thua", "xong", "re", "cua_thang", "cho_sua"]:
		tieng[ten] = AM.nap(ten)
	for ten in ["hanh_lang", "may_thang", "tang_13", "tim", "duoi", "thi_tham", "mua"]:
		am_lap[ten] = AM.vong(self, ten)


func _am_thanh(dt: float) -> void:
	var song := trang_thai != "bat" and trang_thai != "het"
	var trong := vi_tri.z > 2.15
	var gan := 0.0                  # con ma sát tới đâu (0..1)
	if trang_thai == "ruot":
		gan = clampf(1.0 - (vi_tri.distance_to(ma.position) - 0.8) / 7.0, 0.25, 1.0)
	elif trang_thai == "tang13":
		gan = clampf(maxf((ma.position.z + 9.3) / 11.0, soi / 2.6), 0.15, 1.0)
	elif trang_thai == "hien":
		gan = 0.3
	var muc := {
		"mua": 0.0 if bien_13.visible else (0.06 if trong else clampf(0.28 - (vi_tri.z + 9.0) * 0.022, 0.06, 0.28)),
		"hanh_lang": 0.0 if bien_13.visible else (0.45 if trong else 0.9),
		"may_thang": 0.8 if trang_thai in ["thang", "xuong"] or goi_thang > 0.0 else 0.0,
		"tang_13": 0.85 if trang_thai == "tang13" else 0.0,
		"tim": gan * 0.9,
		"duoi": 0.75 * gan if trang_thai in ["ruot", "tang13"] and (trang_thai == "ruot" or t > 3.0) else 0.0,
		"thi_tham": clampf(soi / 1.6, 0.0, 1.0) if trang_thai == "tang13" else (0.35 if trang_thai == "hien" else 0.0)}
	am_lap["tim"].pitch_scale = 0.9 + gan * 0.7
	for ten: String in am_lap:
		AM.chinh(am_lap[ten], muc[ten] if song else 0.0, dt, 1.2 if song else 5.0)
	# cửa thang: kêu mỗi lần đổi chiều
	var huong := signf(cua_mo - cua_cu)
	cua_cu = cua_mo
	if huong != 0.0 and huong != cua_huong:
		keu("cua_thang", 1.0 if huong > 0.0 else 0.92)
	cua_huong = huong
	# chó sủa xa ngoài cửa sổ
	cho_xa -= dt
	if cho_xa <= 0.0:
		cho_xa = randf_range(18.0, 35.0)
		if trang_thai == "giao":
			keu("cho_sua", randf_range(0.75, 0.9))


# ---------- đơn thang máy ----------
func _xuong_thang() -> void:
	don_dau = 2
	trang_thai = "xuong"
	t = 0.0
	ma.visible = false
	dang(false)
	goi_thang = -3.0
	cua_mo = 0.0
	so_thang.text = "▼ 7"
	loi(tr("App báo: ĐÃ GIAO. Chị bán nước từng dặn: \"Thang dừng ở tầng không có nút thì đừng bước ra, đừng nhìn gương.\""), 7.0)


func _mo_tang_13() -> void:
	trang_thai = "tang13"
	t = 0.0
	goi_thang = -2.0
	keu("ting", 0.55)
	bien_13.visible = true
	for l in den_13:
		l.light_energy = 0.7
	env.fog_light_color = Color(0.06, 0.005, 0.005)
	env.ambient_light_energy = 0.05
	ma.position = Vector3(0, 0, -9.3)
	ma.rotation.y = 0.0
	ma.visible = true
	loi(tr("Điện thoại rung: \"Em giao nhầm tầng rồi. Bước ra đây, chị nhận cho.\""), 5.0)


func _bat_tai_cho() -> void:
	# nó hiện ngay sau gáy / trước mặt rồi vồ
	var h := -cam.basis.z
	h.y = 0
	var sau := trang_thai == "tang13" and soi >= 2.6
	var o := vi_tri + h.normalized() * (-0.9 if sau else 0.9)
	ma.position = Vector3(o.x, 0, o.z)
	ma.rotation.y = atan2(vi_tri.x - o.x, vi_tri.z - o.z)
	ma.visible = true
	ma_guong.visible = false
	dang(true)
	anim.advance(0.05)
	_bat()


func _thang_may(dt: float) -> void:
	nhan_cho -= dt
	if trang_thai == "xuong":
		if t < 6.0:
			so_thang.text = "▼ %d" % (7 - int(t / 1.5))
		elif t < 8.0:
			if so_thang.text != "▼ ..":
				so_thang.text = "▼ .."
				keu("ru", 0.7)
				keu("tach", 0.4)
		else:
			so_thang.text = "13"
			_mo_tang_13()
		return
	if trang_thai != "tang13":
		return
	# cửa: bấm chưa đủ thì khép nửa chừng rồi lại bật ra
	var dich := 0.0 if nhan_cua >= SO_NHAN else (0.45 if nhan_cho > 0.35 else 1.0)
	cua_mo = move_toward(cua_mo, dich, dt * 0.9)
	if t > 3.0:
		if toc.visible:
			dang(true)
			anim.speed_scale = TOC_13 / 0.52
			keu("ru")
		ma.position.z += TOC_13 * dt
		if fmod(gio, 0.3) < dt:
			keu("lach", randf_range(0.6, 1.3))
	soi = soi + dt if dang_soi() else maxf(soi - dt * 0.5, 0.0)
	ma_guong.visible = soi > 0.4
	if soi > 0.9 and loi_con < 0.3:
		loi(tr("Trong gương... có ai đứng sau lưng. ĐỪNG NHÌN!"), 1.2)
	ma_guong.position = Vector3(vi_tri.x + 0.16, 0, vi_tri.z - maxf(0.9 - soi * 0.2, 0.4))
	if soi >= 2.6 or vi_tri.z < 2.05 or (ma.position.z > 2.0 and cua_mo > 0.25):
		_bat_tai_cho()
	elif cua_mo == 0.0:
		_het(true)


func _nhan(co: int, mau: Color, giua := false) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", co)
	l.add_theme_color_override("font_color", mau)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 7)
	if giua:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l


func _dung_ui() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)
	GD.lam_dep_cot_truyen(get_node_or_null("/root/CotTruyen"))
	ui.add_child(GD.vien_toi(Color(0, 0.006, 0.01, 0.78), 0.48))
	vien_do = GD.vien_toi(Color(0.7, 0.0, 0.02, 0.85), 0.4)
	vien_do.visible = false
	ui.add_child(vien_do)
	# phiếu đơn
	the_don = PanelContainer.new()
	var trong := StyleBoxEmpty.new()
	trong.content_margin_left = 16
	trong.content_margin_right = 18
	trong.content_margin_top = 14
	trong.content_margin_bottom = 22
	the_don.add_theme_stylebox_override("panel", trong)
	the_don.position = Vector2(18, 16)
	the_don.draw.connect(func() -> void: GD.ve_phieu(the_don, the_don.size, GD.NEN, GD.VANG))
	ui.add_child(the_don)
	chu_don = _nhan(16, GD.KEM)
	chu_don.add_theme_font_override("font", GD.font(false))
	chu_don.add_theme_constant_override("outline_size", 0)
	the_don.add_child(chu_don)
	# tâm ngắm: chấm nhỏ có viền
	var tam := Control.new()
	tam.position = Vector2(640, 360)
	tam.draw.connect(func() -> void:
		tam.draw_circle(Vector2.ZERO, 3.5, Color(0, 0, 0, 0.45), true, -1.0, true)
		tam.draw_circle(Vector2.ZERO, 2.0, Color(1, 0.97, 0.88, 0.75), true, -1.0, true))
	ui.add_child(tam)
	# lời nhắc phím: viên thuốc viền vàng
	chu_nhac = _nhan(21, GD.VANG, true)
	chu_nhac.add_theme_font_override("font", GD.font(true))
	chu_nhac.add_theme_constant_override("outline_size", 0)
	var vien := GD.hop(GD.NEN, Color(GD.VANG, 0.7), 22, 2, 8)
	vien.content_margin_left = 22
	vien.content_margin_right = 22
	chu_nhac.add_theme_stylebox_override("normal", vien)
	chu_nhac.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	chu_nhac.grow_horizontal = Control.GROW_DIRECTION_BOTH
	chu_nhac.grow_vertical = Control.GROW_DIRECTION_BEGIN
	chu_nhac.offset_top = -108
	chu_nhac.offset_bottom = -108
	chu_nhac.visible = false
	ui.add_child(chu_nhac)
	# phụ đề
	chu_loi = _nhan(21, GD.KEM, true)
	chu_loi.add_theme_font_override("font", GD.font(false))
	chu_loi.add_theme_constant_override("outline_size", 5)
	chu_loi.add_theme_stylebox_override("normal", GD.dai_mo(0.82))
	chu_loi.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	chu_loi.offset_left = 190
	chu_loi.offset_right = -190
	chu_loi.offset_top = -24
	chu_loi.offset_bottom = -24
	chu_loi.grow_vertical = Control.GROW_DIRECTION_BEGIN
	chu_loi.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	chu_loi.visible = false
	ui.add_child(chu_loi)
	man = ColorRect.new()
	man.color = Color(0, 0, 0, 0)
	man.set_anchors_preset(Control.PRESET_FULL_RECT)
	man.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(man)
	tem = Control.new()
	tem.set_anchors_preset(Control.PRESET_FULL_RECT)
	tem.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tem.visible = false
	tem.draw.connect(_ve_tem)
	man.add_child(tem)
	chu_man = _nhan(27, GD.KEM, true)
	chu_man.add_theme_font_override("font", GD.font(false))
	chu_man.set_anchors_preset(Control.PRESET_FULL_RECT)
	man.add_child(chu_man)


# khung phiếu và con dấu ở màn hết ca
func _ve_tem() -> void:
	var thang: bool = tem.get_meta("thang", false)
	var mau := GD.LUC if thang else GD.DO
	GD.ve_khung(tem, Rect2(210, 130, 860, 460), mau)
	GD.ve_dau(tem, Vector2(945, 180), tr("ĐÃ GIAO") if thang else tr("HOÀN ĐƠN"), mau, 28)


func loi(s: String, lau := 3.0) -> void:
	chu_loi.text = s
	loi_con = lau


func dang(la_bo: bool) -> void:
	toc.visible = not la_bo
	toc_bo.visible = la_bo
	anim.play("bo" if la_bo else "dung")
	anim.speed_scale = TOC_MA / 0.52 if la_bo else 1.0
	anim.advance(0)


# ---------- hành động ----------
func dang_nhin(o: Vector3, gan := 1.5) -> bool:
	var d := o - cam.position
	return Vector2(d.x, d.z).length() < gan and -cam.basis.z.dot(d.normalized()) > 0.75


func bam_e() -> void:
	if trang_thai in ["het", "bat"]:
		return
	if trang_thai == "tang13":
		if dang_nhin(DONG, 1.3) and nhan_cho <= 0.0 and nhan_cua < SO_NHAN:
			nhan_cua += 1
			nhan_cho = 1.1
			keu("tach", 1.2)
			if nhan_cua < SO_NHAN:
				keu("re")
				loi(tr("Cạch... cửa khép nửa chừng rồi bật ra. Bấm nữa!"), 1.6)
		return
	if trang_thai == "xuong":
		return
	if dang_nhin(CUA):
		so_go += 1
		keu("go", randf_range(0.9, 1.05))
		get_tree().create_timer(0.22).timeout.connect(keu.bind("go", 0.95))
		if so_go <= 3:
			loi([tr("Cốc cốc... \"Shipper tới rồi ạ!\""), tr("Cốc cốc... Không ai trả lời."), tr("Cốc cốc... Bên trong có tiếng móng cào gỗ.")][so_go - 1])
		elif trang_thai == "giao":
			loi(tr("Lần thứ tư. Có tiếng gõ đáp lại... từ phía sau."), 3.0)
			get_tree().create_timer(1.0).timeout.connect(keu.bind("go", 0.7))
			_hien_ma(-7.0)
	elif dang_nhin(NUT) and goi_thang < 0.0 and cua_mo == 0.0:
		keu("tach")
		if not da_dat and trang_thai == "giao":
			loi(tr("Chưa giao xong. Về giờ là mất tiền đơn."))
		else:
			goi_thang = 2.8
			loi(tr("Thang đang lên..."), 2.8)


func bam_f() -> void:
	if trang_thai != "giao" or da_dat or not dang_nhin(CUA, 1.7):
		return
	da_dat = true
	goi_do.visible = true
	keu("tach", 0.6)
	loi(tr("Để đồ trước cửa. Xong. Về thôi."), 2.5)
	get_tree().create_timer(1.8).timeout.connect(func(): if trang_thai == "giao": _hien_ma(-9.4))


func _hien_ma(z: float) -> void:
	trang_thai = "hien"
	t = 0.0
	keu("tach", 0.5)
	ma.position = Vector3(0, 0, z)
	ma.rotation.y = 0.0


func _bat() -> void:
	trang_thai = "bat"
	t = 0.0
	chu_loi.text = ""
	keu("het")
	keu("ru", 1.6)
	keu("go", 0.5)


func _het(thang: bool) -> void:
	var o_13 := don_dau == 2
	trang_thai = "het"
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	man.color = Color(0, 0, 0, 0.92)
	tem.set_meta("thang", thang)
	tem.visible = true
	tem.queue_redraw()
	the_don.visible = false
	vien_do.visible = false
	ma_guong.visible = false
	keu("xong" if thang else "thua", 0.8 if thang else 1.0)
	if thang:
		chu_man.text = tr("HẾT CA  ·  ĐƠN #704  %s\n\nThang xuống tới trệt. Bảng nút không có số 13.\nĐiện thoại báo một đơn mới: phòng 1304.\n\nNhấn R để chơi lại từ đầu") % sao_704
		don_dau = 1
	else:
		chu_man.text = tr("GIAO HÀNG THẤT BẠI  ★☆☆☆☆\n\nKhách đánh giá: \"Shipper ở lại luôn rồi.\"\n\nNhấn R để chơi lại %s") % (tr("từ trong thang máy") if o_13 else tr("đơn này"))


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		quay -= ev.relative.x * 0.0028
		ngang = clampf(ngang - ev.relative.y * 0.0028, -1.2, 1.1)
	elif ev is InputEventMouseButton and ev.pressed and trang_thai != "het":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_E: bam_e()
			KEY_F: bam_f()
			KEY_R:
				if trang_thai == "het" and chu_man.text.begins_with(tr("HẾT CA")):
					get_tree().change_scene_to_file("res://duong.tscn")
				else:
					get_tree().reload_current_scene()
			KEY_2:
				don_dau = 2
				get_tree().reload_current_scene()
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


# ---------- vòng chơi ----------
func _di(dt: float) -> void:
	var v := di_thu
	if Input.is_physical_key_pressed(KEY_W): v.y += 1
	if Input.is_physical_key_pressed(KEY_S): v.y -= 1
	if Input.is_physical_key_pressed(KEY_D): v.x += 1
	if Input.is_physical_key_pressed(KEY_A): v.x -= 1
	var nhanh := chay_thu or Input.is_physical_key_pressed(KEY_SHIFT)
	var toc_di := 2.8 if nhanh else 1.35
	if v != Vector2.ZERO:
		v = v.normalized()
		var h := Basis(Vector3.UP, quay) * Vector3(v.x, 0, -v.y)
		vi_tri += h * toc_di * dt
		buoc_chan += toc_di * dt
		if buoc_chan > (0.95 if nhanh else 0.65):
			buoc_chan = 0.0
			keu("buoc", randf_range(0.8, 1.2))
	var trong_thang := vi_tri.z > 2.15
	var mo := cua_mo > 0.85
	var r := 0.45 if trong_thang else 0.72
	vi_tri.x = clampf(vi_tri.x, -r, r)
	var gan_nhat := 2.55 if trang_thai == "xuong" or (trong_thang and cua_mo < 0.7) else -10.0
	vi_tri.z = clampf(vi_tri.z, gan_nhat, 3.1 if mo and absf(vi_tri.x) <= 0.45 else (3.1 if trong_thang else 2.0))


func _process(dt: float) -> void:
	t += dt
	gio += dt
	if loi_con > 0.0:
		loi_con -= dt
		if loi_con <= 0.0:
			chu_loi.text = ""
	if trang_thai in ["giao", "hien", "ruot", "xuong", "tang13"]:
		_di(dt)
	var nhun := sin(gio * 9.0) * 0.012 if di_thu != Vector2.ZERO or Input.is_physical_key_pressed(KEY_W) else 0.0
	if trang_thai != "bat":
		cam.position = vi_tri + Vector3(0, 1.5 + nhun, 0)
		cam.rotation = Vector3(ngang, quay, 0)
	# thang máy
	if goi_thang >= 0.0:
		goi_thang -= dt
		if goi_thang < 0.0:
			keu("ting")
			goi_thang = -2.0
	if goi_thang == -2.0 and trang_thai != "tang13":
		cua_mo = move_toward(cua_mo, 0.0 if trang_thai == "thang" else 1.0, dt * (1.4 if trang_thai == "thang" else 0.9))
	canh_thang[0].position.x = -0.3 - cua_mo * 0.56
	canh_thang[1].position.x = 0.3 + cua_mo * 0.56
	if trang_thai in ["giao", "ruot"] and cua_mo > 0.8 and vi_tri.z > 2.55:
		trang_thai = "thang"
		t = 0.0
	elif trang_thai == "thang" and cua_mo == 0.0:
		sao_704 = "★★★★★" if so_go <= 3 else "★★★☆☆"
		_xuong_thang()
	_thang_may(dt)
	_cap_nhat_guong()
	_am_thanh(dt)
	# đèn
	var tat := false
	if trang_thai == "hien":
		tat = t < 0.8 or (t > 2.6 and t < 3.3)
		ma.visible = t >= 0.8
		if t >= 3.0 and toc.visible:
			dang(true)
			keu("ru")
		if t >= 3.3:
			trang_thai = "ruot"
			loi(tr("CHẠY! Về thang máy!  (giữ Shift)"), 4.0)
	var nhay := 0.05 if trang_thai == "giao" else 0.18
	for i in den.size():
		var k := 1.0 if randf() > nhay else 0.2
		var toi := tat or trang_thai == "bat" or bien_13.visible
		den[i].light_energy = 0.0 if toi else 0.5 * k
		bong[i].visible = not toi and k > 0.5
		quang[i].visible = bong[i].visible
	# chớp ngoài cửa sổ, sấm theo sau
	chop_cho -= dt
	if chop_cho <= 0.0:
		chop_cho = randf_range(13.0, 27.0)
		chop_t = 0.0
		get_tree().create_timer(randf_range(0.6, 1.5)).timeout.connect(func() -> void:
			if trang_thai != "tang13": GD.tieng(self, "sam", 0.55, randf_range(0.8, 1.0)))
	chop_t += dt
	var loe := not bien_13.visible and (chop_t < 0.1 or (chop_t > 0.2 and chop_t < 0.32))
	den_so.light_energy = 4.0 if loe else 0.6
	den_so.omni_range = 7.0 if loe else 2.5
	# viền đỏ đập theo tim khi nó tới gần
	var nguy := trang_thai in ["ruot", "tang13"]
	vien_do.visible = nguy
	if nguy:
		var sat := 1.0 if trang_thai == "ruot" else clampf(maxf((ma.position.z + 9.3) / 11.0, soi / 2.6), 0.0, 1.0)
		vien_do.modulate.a = 0.15 + 0.3 * sat + 0.35 * pow(absf(sin(gio * (3.0 + sat * 2.5))), 6.0)
	# con ma
	if trang_thai == "ruot":
		var d := vi_tri - ma.position
		d.y = 0
		ma.rotation.y = lerp_angle(ma.rotation.y, atan2(d.x, d.z), 1.0 - exp(-6.0 * dt))
		ma.position += d.normalized() * TOC_MA * dt
		ma.position.z = minf(ma.position.z, 1.7)
		if fmod(gio, 0.22) < dt:
			keu("lach", randf_range(0.6, 1.4))
		if d.length() < 0.8:
			_bat()
	elif trang_thai == "bat":
		# mặt nó dí sát vào máy
		var dau := xuong.global_transform * xuong.get_bone_global_pose(xuong.find_bone("head")).origin
		var truoc := ma.global_basis.z
		var dich := dau + truoc * maxf(0.62 - t * 0.5, 0.3) + Vector3(randf() - 0.5, randf() - 0.5, 0) * 0.025
		cam.position = cam.position.lerp(dich, 1.0 - exp(-14.0 * dt))
		cam.look_at(dau)
		if t > 1.5:
			_het(false)
	# chữ
	var don_1 := tr("2:%02d SÁNG   ·   ĐƠN #704\nCơm tấm sườn bì chả — 35.000đ\n\nGhi chú của khách:\n\"Gõ BA tiếng. Không ai mở thì\nđể đó. Đừng gõ lần thứ tư.\"") % (13 + int(gio / 20.0))
	chu_don.text = don_1 if don_dau == 1 else tr("2:%02d SÁNG   ·   ĐANG XUỐNG TRỆT\n\nLời chị bán nước:\n\"Thang dừng ở tầng không có nút\nthì ĐỪNG BƯỚC RA,\nĐỪNG NHÌN GƯƠNG.\"") % (21 + int(gio / 20.0))
	var nhac := ""
	if trang_thai != "het" and trang_thai != "bat":
		if trang_thai == "tang13":
			if dang_nhin(DONG, 1.3) and nhan_cua < SO_NHAN:
				nhac = tr("[E] Đóng cửa")
		elif trang_thai == "xuong":
			pass
		elif dang_nhin(CUA, 1.7):
			nhac = tr("[E] Gõ cửa") + (tr("     [F] Đặt đồ xuống") if not da_dat and so_go >= 3 else "")
		elif dang_nhin(NUT) and goi_thang == -1.0:
			nhac = tr("[E] Gọi thang máy")
		elif cua_mo > 0.8 and trang_thai != "thang":
			nhac = tr("Bước vào thang!")
	chu_nhac.text = nhac
	chu_nhac.visible = nhac != ""
	chu_loi.visible = chu_loi.text != "" and trang_thai != "het"
