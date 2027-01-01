extends Node3D
## Thành phố đêm: chạy tự do, giao bốn đơn. W ga · S thắng/lùi · A/D lái · Q (giữ) ngoái lại · Space bấm còi
## R chơi lại · Enter bỏ qua, tới thẳng chung cư.

const VMAX := 11.0
const V_MA := 6.6               # nó bò theo
const NUT := 120.0              # cạnh một ô phố
const NGA := 6.0                # nửa cạnh ngã tư
const RONG := {"hem": 7.0, "neon": 12.0, "cho": 8.0, "cau": 8.4, "mo": 7.5,
	"vien": 9.0, "hom": 8.0, "ben": 7.0, "benxe": 9.0, "xang": 9.0, "tro": 6.5, "cvien": 8.0, "ray": 7.0, "chua": 7.5, "truong": 8.0}   # bề rộng chạy được
const TEN_KHU := {"hem": "Hẻm cũ", "neon": "Đại lộ neon", "cho": "Chợ đêm", "cau": "Cầu sắt", "mo": "Đường nghĩa địa",
	"vien": "Bệnh viện", "hom": "Trại hòm", "ben": "Bến đò", "benxe": "Bến xe", "xang": "Cây xăng", "tro": "Xóm trọ",
	"cvien": "Hội chợ", "ray": "Ga xép", "chua": "Chùa hoang", "truong": "Trường cũ"}
# đoạn đường: [từ nút, tới nút, khu]  — nút (i, j): x = (i-1)*120, z = -j*120
const DOAN := [
	[0, 0, 1, 0, "cho"], [1, 0, 2, 0, "hem"], [0, 1, 1, 1, "neon"], [1, 1, 2, 1, "neon"], [0, 2, 1, 2, "mo"], [1, 2, 2, 2, "hem"],
	[0, 0, 0, 1, "hem"], [0, 1, 0, 2, "mo"], [1, 0, 1, 1, "hem"], [1, 1, 1, 2, "neon"], [2, 0, 2, 1, "cau"], [2, 1, 2, 2, "cho"]]
static var DON := [       # 3 đơn đầu được thay bằng đơn bốc ngẫu nhiên mỗi đêm
	["Trà sữa ít đường", "Sạp số 7, CHỢ ĐÊM", Vector3(-62, 0, 0), "Gói kỹ giùm, đừng để nó nguội."],
	["Hủ tiếu gõ", "Quán khuya, ĐẠI LỘ NEON", Vector3(62, 0, -120), "Bóp còi một cái rồi hẵng giao."],
	["Một xấp giấy tiền", "Gốc đa, ĐƯỜNG NGHĨA ĐỊA", Vector3(-120, 0, -182), "Giao xong chạy liền, đừng nán lại."],
	["Cơm tấm sườn bì chả", "CHUNG CƯ 13/4, phòng 704", Vector3(0, 0, -246), "Gõ BA tiếng thôi."]]

## "don_moi", "giao_xong", "va_cham", "coi", "bat_dau_bat", "thua", "toi_noi"
signal chuyen(ten: String)
const PHAN := ["res://them/chi_tiet.gd", "res://them/pho_dong.gd", "res://them/don_ma.gd", "res://them/am_thanh.gd", "res://them/bong.gd", "res://them/ban_do.gd", "res://them/giao_dien.gd", "res://them/quai.gd", "res://them/vung_moi.gd"]
var phan: Array[Node] = []      # phần cắm thêm, mỗi phần có biến `game`

static var da_giao := 0         # chơi lại giữ số đơn đã xong

var vi_tri := Vector3(0, 0, -12)
var quay := 0.0
var v := 0.0
var gio := 0.0
var t := 0.0
var trang_thai := "chay"        # chay, bat, het, toi
var su_kien := ""               # "", "sau" (ngồi sau lưng), "ruot" (bò theo)
var su_kien_t := 0.0
var da_xay := {}                # sự kiện đã gặp
var ma_cho := 25.0              # giây tới lần thấy người đứng kế tiếp
var vet: Array[Vector3] = []    # vết bánh xe, con ma bò theo
var khoang := 99.0
var va_cham := 0
var rung := 0.0
var ga_thu := 0.0               # cho bài tự chơi
var lai_thu := 0.0
var ngoai_thu := false
var loi_con := 0.0
var den_cho := 0.0

var cam: Camera3D
var xe: Node3D
var kho: Dictionary = {}        # tên món -> MeshInstance3D mẫu
var duong_di: Array = []        # [Rect2, khu]
var cot: Array = []             # [vị trí, màu, mạnh]
var den: Array[OmniLight3D] = []
var pha: SpotLight3D
var guong_vp: SubViewport
var guong_cam: Camera3D
var ma_dung: Node3D
var ma_sau: Node3D
var ma_bo: Node3D
var cot_dich: Node3D
var ban_do: Control
var chu_don: Label
var chu_loi: Label
var man: ColorRect
var chu_man: Label
var may_no: AudioStreamPlayer
var tieng: Dictionary = {}


func _am(dai: float, tan: float, on_: float, to: float, lap := false) -> AudioStreamWAV:
	var hz := 22050
	var d := PackedByteArray()
	d.resize(int(dai * hz) * 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in int(dai * hz):
		var g := float(i) / hz
		var song := sin(TAU * tan * g) + 0.5 * sin(TAU * tan * 2.0 * g) + 0.3 * sin(TAU * tan * 3.0 * g) if lap else sin(TAU * tan * g)
		var k := (1.0 if lap else exp(-g * 5.0 / dai)) * to
		d.encode_s16(i * 2, int(clampf((song * (1.0 - on_) + rng.randf_range(-1, 1) * on_) * k, -1, 1) * 30000))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = hz
	w.data = d
	if lap:
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = d.size() / 2
	return w


func keu(ten: String, cao := 1.0) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = tieng[ten]
	p.pitch_scale = cao
	add_child(p)
	p.finished.connect(p.queue_free)
	p.play()


func loi(c: String, lau := 3.0) -> void:
	chu_loi.text = c
	loi_con = lau


func _nut(i: int, j: int) -> Vector3:
	return Vector3((i - 1) * NUT, 0, -j * NUT)


func _mon(ten: String, o: Vector3, xoay := 0.0, xa := 60.0, co := 1.0) -> MeshInstance3D:
	var n: MeshInstance3D = kho[ten].duplicate()
	add_child(n)
	n.position = o
	n.rotation = Vector3(0, xoay, 0)
	n.scale = Vector3.ONE * co
	n.visibility_range_end = xa
	return n


func _khoi(co: Vector3, o: Vector3, vl: Material, xa := 80.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = co
	b.subdivide_width = int(co.x / 2.0)
	b.subdivide_depth = int(co.z / 2.0)
	mi.mesh = b
	mi.material_override = vl
	mi.position = o
	mi.visibility_range_end = xa
	add_child(mi)
	return mi


func _mau(c: Color, nham := 0.9, kim := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = nham
	m.metallic = kim
	return m


func _dung_thanh_pho() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var nhua := _mau(Color.WHITE, 0.35)
	nhua.albedo_texture = load("res://tex_game/duong.jpg")
	nhua.uv1_triplanar = true
	nhua.uv1_world_triplanar = true
	nhua.uv1_scale = Vector3(0.22, 0.22, 0.22)
	var le: StandardMaterial3D = nhua.duplicate()
	le.albedo_color = Color(1.7, 1.55, 1.35)
	le.roughness = 0.85
	var dat := _mau(Color(0.035, 0.05, 0.035))
	var nuoc := _mau(Color(0.02, 0.05, 0.08), 0.08, 0.6)
	var vach := _mau(Color(0.55, 0.5, 0.35), 0.6)
	# đất nền (chừa khúc sông dưới cầu)
	_khoi(Vector3(320, 0.1, 420), Vector3(-55, -0.6, -120), dat, 0.0)
	_khoi(Vector3(80, 0.1, 420), Vector3(178, -0.6, -120), dat, 0.0)
	_khoi(Vector3(34, 0.1, 420), Vector3(121, -2.2, -60), nuoc, 0.0)
	for i in 3:
		for j in 3:
			var n := _nut(i, j)
			_khoi(Vector3(NGA * 2, 0.1, NGA * 2), n + Vector3(0, -0.05, 0), nhua)
			duong_di.append([Rect2(n.x - NGA, n.z - NGA, NGA * 2, NGA * 2), "nga"])
			_ngoai_nga_tu(i, j, n, rng)
	for d: Array in DOAN:
		var a := _nut(d[0], d[1])
		var b := _nut(d[2], d[3])
		var khu: String = d[4]
		var w: float = RONG[khu]
		var h := (b - a).normalized()
		var p := Vector3(-h.z, 0, h.x)           # ngang đường
		var giua := (a + b) / 2.0
		var dai := NUT - NGA * 2
		var doc := absf(h.z) > 0.5
		duong_di.append([Rect2(giua.x - (w / 2 if doc else dai / 2), giua.z - (dai / 2 if doc else w / 2), w if doc else dai, dai if doc else w), khu])
		var xoay := atan2(-h.x, -h.z)
		for k in int(dai / 6.0):
			var o := a + h * (NGA + 3.0 + k * 6.0)
			_khoi(Vector3(w if doc else 6.0, 0.1, 6.0 if doc else w), o + Vector3(0, -0.05, 0), nhua, 90.0)
			if khu != "hem" and khu != "cho" and k % 2 == 0:
				_khoi(Vector3(0.14 if doc else 2.6, 0.02, 2.6 if doc else 0.14), o + Vector3(0, 0.005, 0), vach, 45.0)
			if khu != "cau":
				for ben: float in [-1.0, 1.0]:
					_khoi(Vector3(1.4 if doc else 6.0, 0.1, 6.0 if doc else 1.4), o + p * ben * (w / 2 + 0.7) + Vector3(0, -0.01, 0), le, 60.0)
		match khu:
			"hem", "neon", "cho":
				var le_nha := w / 2 + (0.9 if khu == "hem" else (2.6 if khu == "neon" else 2.4))
				for ben: float in [-1.0, 1.0]:
					var s := NGA + 4.0
					var truoc := 0
					while s < NUT - NGA - 3.0:
						truoc = (truoc + 1 + rng.randi() % 3) % 4
						var o := a + h * s + p * ben * le_nha
						var q: float = atan2(-p.x * ben, -p.z * ben)     # mặt tiền quay ra đường
						_mon("nha_%d" % truoc, o, q, 55.0)
						if khu == "neon" and rng.randf() < 0.45:
							_mon("neon_%d" % (rng.randi() % 4), o - p * ben * 0.25 + h * 1.4, xoay, 60.0)
							if rng.randf() < 0.5:
								cot.append([o - p * ben * 1.6 + Vector3(0, 3.2, 0), [Color(1, 0.2, 0.55), Color(0.15, 0.8, 1.0), Color(1, 0.7, 0.15), Color(0.3, 1, 0.4)][rng.randi() % 4], 1.8])
						s += 4.02
			"mo":
				for ben: float in [-1.0, 1.0]:
					var s := NGA + 3.0
					while s < NUT - NGA - 2.0:
						for hang in (3 if ben < 0 else 1):
							if rng.randf() < (0.85 if ben < 0 else 0.3):
								_mon("mo_%d" % (rng.randi() % 2), a + h * s + p * ben * (w / 2 + 2.4 + hang * 2.6), atan2(p.x * ben, p.z * ben) + rng.randf_range(-0.15, 0.15), 50.0)
						s += rng.randf_range(2.2, 3.4)
				for k in 5:
					_mon("cay", a + h * (18.0 + k * 22.0) + p * (w / 2 + 1.5), rng.randf() * TAU, 65.0, rng.randf_range(0.9, 1.4))
				_mon("cay_da", a + h * 62.0 + p * -(w / 2 + 3.6), 0.0, 90.0)
			"cau":
				for k in int(dai / 12.0):
					_mon("cau", a + h * (NGA + 6.0 + k * 12.0), xoay, 100.0)
		if khu == "cho":
			for ben: float in [-1.0, 1.0]:
				var s := NGA + 5.0
				while s < NUT - NGA - 4.0:
					_mon("sap", a + h * s + p * ben * (w / 2 + 0.95), atan2(p.x * ben, p.z * ben) + PI, 50.0)
					s += rng.randf_range(3.2, 5.0)
			for k in 10:
				var o := a + h * (12.0 + k * 10.5)
				_mon("day_den", o, xoay + PI / 2 if false else xoay, 55.0)
				cot.append([o + Vector3(0, 3.1, 0), Color(1.0, 0.66, 0.3), 1.6])
		if khu == "neon":
			for k in 7:
				_mon("bon_hoa", a + h * (20.0 + k * 13.0) , xoay, 55.0, 0.6) if false else null
				for ben: float in [-1.0, 1.0]:
					_mon("cay", a + h * (14.0 + k * 14.0) + p * ben * (w / 2 + 0.8), rng.randf() * TAU, 55.0, 0.85)
		# cột đèn
		var k := 0
		var s := 16.0
		while s < NUT - 12.0:
			var ben := 1.0 if k % 2 == 0 else -1.0
			if khu != "cho":
				var o := a + h * s + p * ben * (w / 2 + 0.35)
				var q: float = atan2(p.z * ben, -p.x * ben)      # tay đèn chìa ra đường
				_mon("cot_dien", o, q, 70.0)
				var mau := Color(1.0, 0.68, 0.34)
				if khu == "cau":
					mau = Color(1.0, 0.5, 0.12)
				elif khu == "mo":
					mau = Color(0.6, 0.78, 0.9)
				cot.append([o - p * ben * 1.0 + Vector3(0, 5.1, 0), mau, 1.4 if khu == "mo" else 2.4])
			s += 34.0 if khu == "mo" else 18.0
			k += 1
		# xe dựng lề
		if khu == "hem" or khu == "neon":
			var s2 := 12.0
			while s2 < NUT - 12.0:
				var ben := 1.0 if rng.randf() < 0.5 else -1.0
				_mon(["xe_do", "xe_xanh", "thung_rac"][rng.randi() % 3], a + h * s2 + p * ben * (w / 2 + 0.25), xoay + rng.randf_range(-0.2, 0.2), 40.0)
				s2 += rng.randf_range(6.0, 13.0)
	# cổng chung cư ở đầu phía bắc
	_mon("cong", Vector3(0, 0, -250), 0.0, 100.0)
	duong_di.append([Rect2(-3.5, -248, 7, 3), "hem"])


func _ngoai_nga_tu(i: int, j: int, n: Vector3, rng: RandomNumberGenerator) -> void:
	# bốn góc: đèn chớp vàng, vàng mã, cao ốc phía sau
	_mon("den_gt", n + Vector3(NGA + 0.4, 0, NGA + 0.4), 0.0, 70.0)
	_mon("den_gt", n + Vector3(-NGA - 0.4, 0, -NGA - 0.4), PI, 70.0)
	cot.append([n + Vector3(NGA, 3.4, NGA), Color(1.0, 0.7, 0.1), 1.2])
	if (i + j) % 2 == 1:
		var o := n + Vector3(-NGA - 0.2, 0, NGA + 0.2)
		_mon("vang_ma", o, rng.randf() * 3.0, 50.0)
		cot.append([o + Vector3(0, 0.6, 0), Color(1.0, 0.45, 0.1), 1.6])
	for gx: float in [-1.0, 1.0]:
		for gz: float in [-1.0, 1.0]:
			_mon("cao_oc_%d" % (rng.randi() % 2), n + Vector3(gx * rng.randf_range(20, 30), 0, gz * rng.randf_range(20, 30)), (rng.randi() % 4) * PI / 2, 140.0)
	# nút ở rìa: chặn hướng không có đường bằng nhà
	for d in [[-1, 0], [1, 0], [0, -1], [0, 1]]:
		if i + d[0] >= 0 and i + d[0] <= 2 and j + d[1] >= 0 and j + d[1] <= 2:
			continue
		if i == 1 and j == 2 and d[1] == 1:
			continue                                   # lối vào chung cư
		if preload("res://them/don_hang.gd").VUNG.any(func(x: Array) -> bool: return x[1] == i and x[2] == j and x[3] == d[0] and x[4] == d[1]):
			continue                                   # đường ra nơi mới
		var h := Vector3(d[0], 0, -d[1])
		var p := Vector3(-h.z, 0, h.x)
		for k in range(-2, 3):
			_mon("nha_%d" % (rng.randi() % 4), n + h * (NGA + 1.2) + p * k * 4.02, atan2(-h.x, -h.z), 70.0)


func _ma(lop_guong := false) -> Node3D:
	var m: Node3D = (load("res://mo_hinh/ma_bo.glb") as PackedScene).instantiate()
	add_child(m)
	var a: AnimationPlayer = m.find_child("AnimationPlayer", true, false)
	for ten in ["dung", "bo"]:
		a.get_animation(ten).loop_mode = Animation.LOOP_LINEAR
	_dang(m, false)
	if lop_guong:
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			mi.layers = 2
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	return m


func _dang(m: Node3D, bo: bool) -> void:
	m.find_child("toc", true, false).visible = not bo
	m.find_child("toc_bo", true, false).visible = bo
	var a: AnimationPlayer = m.find_child("AnimationPlayer", true, false)
	a.play("bo" if bo else "dung")
	a.speed_scale = 4.0 if bo else 1.0


# phần nào có duoc_giao(so_don) trả false thì đơn chưa giao được
func _phan_cho_giao() -> bool:
	for n in phan:
		if n.has_method("duoc_giao") and not n.duoc_giao(da_giao):
			return false
	return true


func khu_tai(o: Vector3) -> String:
	for d in duong_di:
		if d[0].has_point(Vector2(o.x, o.z)):
			return d[1]
	return ""


func _tren_duong(o: Vector3) -> bool:
	return khu_tai(o) != ""


func _ready() -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.022, 0.034, 0.055)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.4, 0.52, 0.75)
	e.ambient_light_energy = 0.5
	e.fog_enabled = true
	e.fog_light_color = Color(0.035, 0.052, 0.072)
	e.fog_density = 0.024
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	var trang := DirectionalLight3D.new()
	trang.rotation_degrees = Vector3(-50, 35, 0)
	trang.light_color = Color(0.5, 0.65, 0.95)
	trang.light_energy = 0.35
	add_child(trang)
	var ct := get_node_or_null("/root/CotTruyen")
	if ct:
		ct.gan_don(self)
	var goi: Array = []
	for f in ["res://mo_hinh/pho.glb", "res://mo_hinh/tp.glb", "res://mo_hinh/dau_xe.glb"]:   # dau_xe bản chi tiết đè bản cũ
		var g: Node = (load(f) as PackedScene).instantiate()
		goi.append(g)
		for mi in g.find_children("*", "MeshInstance3D", true, false):
			kho[String(mi.name)] = mi
	_dung_thanh_pho()
	for k in 7:
		var l := OmniLight3D.new()
		l.omni_range = 11.0
		add_child(l)
		den.append(l)
	xe = Node3D.new()
	add_child(xe)
	var dau: MeshInstance3D = kho["dau_xe"].duplicate()
	dau.position = Vector3.ZERO
	xe.add_child(dau)
	cam = Camera3D.new()
	cam.fov = 70
	cam.near = 0.05
	cam.far = 200.0
	cam.cull_mask = 0xFFFFF & ~2
	xe.add_child(cam)
	pha = SpotLight3D.new()
	pha.position = Vector3(0, 0.95, -0.95)
	pha.rotation_degrees = Vector3(-4, 0, 0)
	pha.spot_range = 30.0
	pha.spot_angle = 33.0
	pha.light_energy = 2.2
	pha.light_color = Color(1.0, 0.94, 0.8)
	xe.add_child(pha)
	var yen := OmniLight3D.new()
	yen.position = Vector3(0.1, 1.35, -0.25)
	yen.light_color = Color(0.6, 0.75, 1.0)
	yen.light_energy = 0.35
	yen.omni_range = 1.1
	xe.add_child(yen)
	_dung_guong()
	_dung_ban_do()
	ma_dung = _ma()
	ma_sau = _ma(true)
	ma_sau.reparent(xe, false)
	ma_sau.position = Vector3(0.17, -0.12, 0.75)
	ma_sau.rotation.y = PI
	ma_bo = _ma()
	for g in goi:
		g.queue_free()
	_dung_dich()
	tieng = {"dung": _am(0.35, 70.0, 0.75, 0.9), "ting": _am(0.7, 1240.0, 0.0, 0.3), "ru": _am(1.4, 62.0, 0.45, 1.0),
		"lach": _am(0.11, 210.0, 0.85, 0.35), "coi": _am(0.45, 415.0, 0.0, 0.8, true)}
	may_no = AudioStreamPlayer.new()
	may_no.stream = _am(1.0, 42.0, 0.18, 0.14, true)
	add_child(may_no)
	may_no.play()
	_dung_ui()
	for f: String in PHAN:
		if ResourceLoader.exists(f):
			var n: Node = load(f).new()
			n.set("game", self)
			add_child(n)
			phan.append(n)
	_don_moi()


func _dung_dich() -> void:
	cot_dich = Node3D.new()
	add_child(cot_dich)
	var m := _mau(Color(0.3, 1.0, 0.6, 0.28))
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var c := CylinderMesh.new()
	c.top_radius = 1.6
	c.bottom_radius = 1.6
	c.height = 6.0
	c.cap_top = false
	c.cap_bottom = false
	var mi := MeshInstance3D.new()
	mi.mesh = c
	mi.material_override = m
	mi.position.y = 3.0
	cot_dich.add_child(mi)


func _don_moi() -> void:
	if da_giao >= DON.size():
		da_giao = 0
	var d: Array = DON[da_giao]
	cot_dich.position = d[2]
	keu("ting")
	chuyen.emit("don_moi")
	loi(tr("Đơn %d/4: %s → %s.  \"%s\"") % [da_giao + 1, tr(d[0]), tr(d[1]), tr(d[3])], 6.0)


func _dung_guong() -> void:
	guong_vp = SubViewport.new()
	guong_vp.size = Vector2i(256, 148)
	add_child(guong_vp)
	guong_cam = Camera3D.new()
	guong_cam.fov = 38
	guong_cam.far = 45.0
	guong_vp.add_child(guong_cam)
	var vl := StandardMaterial3D.new()
	vl.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	vl.albedo_texture = guong_vp.get_texture()
	vl.albedo_color = Color(1.25, 1.3, 1.35)
	vl.uv1_scale = Vector3(-1, 1, 1)
	vl.uv1_offset = Vector3(1, 0, 0)
	for ben: float in [-1.0, 1.0]:
		var q := QuadMesh.new()
		q.size = Vector2(0.15, 0.085)
		var m := MeshInstance3D.new()
		m.mesh = q
		m.material_override = vl
		m.position = Vector3(ben * 0.379, 1.265, -0.595)
		m.rotation_degrees = Vector3(0, -ben * 18.0, 0)
		xe.add_child(m)


func _dung_ban_do() -> void:
	var chu := Label3D.new()
	chu.name = "ban_do"
	chu.font_size = 40
	chu.pixel_size = 0.0004
	chu.modulate = Color(0.5, 1.0, 0.7)
	chu.position = Vector3(0.125, 1.152, -0.486)
	chu.rotation_degrees = Vector3(-28, 0, 0)
	xe.add_child(chu)


func _dung_ui() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)
	var nen := StyleBoxFlat.new()
	nen.bg_color = Color(0.03, 0.05, 0.07, 0.8)
	nen.set_corner_radius_all(14)
	nen.set_content_margin_all(14)
	var hop := PanelContainer.new()
	hop.add_theme_stylebox_override("panel", nen)
	hop.position = Vector2(20, 20)
	ui.add_child(hop)
	chu_don = Label.new()
	chu_don.add_theme_font_size_override("font_size", 19)
	hop.add_child(chu_don)
	chu_loi = Label.new()
	chu_loi.add_theme_font_size_override("font_size", 23)
	chu_loi.add_theme_color_override("font_outline_color", Color.BLACK)
	chu_loi.add_theme_constant_override("outline_size", 7)
	chu_loi.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	chu_loi.set_anchors_preset(Control.PRESET_TOP_WIDE)
	chu_loi.offset_top = 170
	chu_loi.offset_left = 260
	chu_loi.offset_right = -260
	chu_loi.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	ui.add_child(chu_loi)
	man = ColorRect.new()
	man.color = Color(0, 0, 0, 0)
	man.set_anchors_preset(Control.PRESET_FULL_RECT)
	man.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(man)
	chu_man = Label.new()
	chu_man.add_theme_font_size_override("font_size", 32)
	chu_man.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	chu_man.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	chu_man.set_anchors_preset(Control.PRESET_FULL_RECT)
	man.add_child(chu_man)
	ban_do = Control.new()
	ban_do.position = Vector2(1280 - 230, 20)
	ban_do.size = Vector2(210, 270)
	ban_do.draw.connect(_ve_ban_do)
	ui.add_child(ban_do)
	ui.move_child(man, -1)


func toi_chung_cu() -> void:
	da_giao = 0
	preload("res://main.gd").don_dau = 1
	get_tree().change_scene_to_file("res://main.tscn")


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.physical_keycode == KEY_R:
			get_tree().reload_current_scene()
		elif ev.physical_keycode == KEY_ENTER:
			toi_chung_cu()
		elif ev.physical_keycode == KEY_SPACE:
			bop_coi()


func bop_coi() -> void:
	keu("coi")
	chuyen.emit("coi")


func _bat() -> void:
	trang_thai = "bat"
	chuyen.emit("bat_dau_bat")
	t = 0.0
	chu_loi.text = ""
	may_no.stop()
	keu("ru", 1.6)
	ma_dung.visible = false
	ma_sau.visible = false
	ma_bo.visible = true
	var h := -xe.global_basis.z
	ma_bo.position = vi_tri + h * 1.6
	ma_bo.rotation.y = atan2(-h.x, -h.z)
	_dang(ma_bo, true)


func _su_kien(dt: float, ngoai: bool) -> void:
	su_kien_t += dt
	var khu := khu_tai(vi_tri)
	if su_kien == "":
		# người ngồi nhờ: rời gốc đa sau khi giao giấy tiền
		if da_giao >= 3 and not da_xay.has("sau") and su_kien_t > 5.0:
			su_kien = "sau"
			su_kien_t = 0.0
			da_xay["sau"] = true
			ma_sau.visible = true
			keu("ting")
			loi(tr("Tin nhắn: \"Cho chị đi nhờ một đoạn nha.\"  Yên sau nặng xuống. ĐỪNG NGOÁI LẠI."), 6.0)
		elif khu == "cau" and not da_xay.has("ruot") and absf(vi_tri.z + 60.0) < 30.0:
			su_kien = "ruot"
			su_kien_t = 0.0
			da_xay["ruot"] = true
			vet.clear()
			loi(tr("Trên cầu có tiếng móng cào sắt phía sau. ĐỪNG DỪNG XE."), 5.0)
			keu("ru")
	elif su_kien == "sau":
		if ngoai and su_kien_t > 0.8:
			_bat()
		elif su_kien_t > 16.0:
			su_kien = ""
			su_kien_t = 0.0
			ma_sau.visible = false
			loi(tr("Yên sau nhẹ bẫng. Chị xuống rồi."), 4.0)
	elif su_kien == "ruot":
		if vet.is_empty() or vet[-1].distance_to(vi_tri) > 1.0:
			vet.append(vi_tri)
		if su_kien_t > 1.5:
			if not ma_bo.visible:
				ma_bo.visible = true
				ma_bo.position = vi_tri + xe.global_basis.z * 13.0
				_dang(ma_bo, true)
			var dich := vet[0] if not vet.is_empty() else vi_tri
			var h := dich - ma_bo.position
			if h.length() < 0.6 and vet.size() > 0:
				vet.remove_at(0)
			ma_bo.position += h.normalized() * minf(V_MA * dt, h.length())
			if h.length() > 0.1:
				ma_bo.rotation.y = atan2(h.x, h.z)
			khoang = ma_bo.position.distance_to(vi_tri)
			if fmod(gio, 0.16) < dt:
				keu("lach", randf_range(0.7, 1.4))
			if khoang < 1.4:
				_bat()
			elif su_kien_t > 22.0 or khoang > 30.0:
				su_kien = ""
				su_kien_t = 0.0
				ma_bo.visible = false
				khoang = 99.0
				loi(tr("Tiếng cào tắt hẳn. Thoát rồi."), 4.0)
	# thỉnh thoảng có người đứng bên đường rồi biến mất
	var h := -xe.global_basis.z
	if ma_dung.visible:
		var d := ma_dung.position - vi_tri
		if d.length() < 9.0 or d.length() > 60.0:
			ma_dung.visible = false
			if d.length() < 9.0:
				keu("ru", 1.4)
	elif da_giao >= 1 and su_kien == "" and v > 4.0:
		ma_cho -= dt
		if ma_cho <= 0.0:
			var o := vi_tri + h * 24.0 + Vector3(-h.z, 0, h.x) * (2.4 if randf() < 0.5 else -2.4)
			if _tren_duong(o):
				ma_dung.position = o
				ma_dung.rotation.y = atan2(-h.x, -h.z)
				ma_dung.visible = true
				ma_cho = randf_range(30.0, 55.0)


func _lai_xe(dt: float) -> void:
	var ga := ga_thu
	if Input.is_physical_key_pressed(KEY_W): ga = 1.0
	if Input.is_physical_key_pressed(KEY_S): ga = -1.0
	var lai := lai_thu
	if Input.is_physical_key_pressed(KEY_A): lai -= 1.0
	if Input.is_physical_key_pressed(KEY_D): lai += 1.0
	if ga > 0:
		v = move_toward(v, VMAX, 4.5 * dt)
	elif ga < 0:
		v = move_toward(v, -2.0, (10.0 if v > 0 else 2.0) * dt)
	else:
		v = move_toward(v, 0.0, 1.8 * dt)
	quay -= lai * clampf(v / 3.0, -1.0, 1.0) * (2.0 - 0.9 * absf(v) / VMAX) * dt
	var buoc := Basis(Vector3.UP, quay) * Vector3(0, 0, -v * dt)
	if _tren_duong(vi_tri + buoc):
		vi_tri += buoc
	else:
		# quệt lề: trượt theo cạnh đường
		var trot := false
		for b in [Vector3(buoc.x, 0, 0), Vector3(0, 0, buoc.z)]:
			if b.length() > buoc.length() * 0.35 and _tren_duong(vi_tri + b):
				vi_tri += b
				trot = true
				break
		v = move_toward(v, 0.0, (6.0 if trot else 40.0) * dt)
		if not trot and absf(v) > 2.0:
			rung = 0.4
			va_cham += 1
			keu("dung")
			chuyen.emit("va_cham")
			v = 0.0
	xe.rotation = Vector3(0, quay, lerpf(xe.rotation.z, lai * minf(v / VMAX, 1.0) * 0.12, dt * 6.0))
	may_no.pitch_scale = 0.8 + absf(v) * 0.1


func _process(dt: float) -> void:
	gio += dt
	t += dt
	rung = maxf(rung - dt, 0.0)
	if loi_con > 0.0:
		loi_con -= dt
		if loi_con <= 0.0:
			chu_loi.text = ""
	var ngoai := ngoai_thu or Input.is_physical_key_pressed(KEY_Q)
	if trang_thai == "chay":
		_lai_xe(dt)
		xe.position = vi_tri
		var xoc := sin(gio * 31.0) * 0.004 * (v / VMAX) + (randf() - 0.5) * rung * 0.08
		cam.position = Vector3(0, 1.52 + xoc, 0.05)
		cam.rotation = Vector3(-0.27, PI, 0) if ngoai else Vector3(-0.28, 0, 0)
		_su_kien(dt, ngoai)
		var dich: Vector3 = DON[da_giao][2]
		var cach := Vector2(dich.x - vi_tri.x, dich.z - vi_tri.z).length()
		if cach < 3.6 and trang_thai == "chay":   # vừa bị bắt thì không được tính giao
			if da_giao == DON.size() - 1:
				trang_thai = "toi"
				t = 0.0
				may_no.stop()
				keu("ting")
				chuyen.emit("toi_noi")
			elif not _phan_cho_giao():
				pass                            # phần cắm thêm đang giữ đơn
			elif absf(v) < 1.0:
				chuyen.emit("giao_xong")
				da_giao += 1
				su_kien_t = 0.0
				_don_moi()
			elif chu_loi.text == "":
				loi(tr("Tới nơi rồi. Bóp thắng (S) để giao."), 1.5)
	elif trang_thai == "toi":
		man.color.a = minf(t / 1.2, 1.0)
		chu_man.text = tr("CHUNG CƯ 13/4\n\nĐơn cuối đêm: phòng 704, tầng 7.")
		if t > 3.5:
			toi_chung_cu()
			return
	elif trang_thai == "bat":
		var xg: Skeleton3D = ma_bo.find_child("Skeleton3D", true, false)
		var dau := xg.global_transform * xg.get_bone_global_pose(xg.find_bone("head")).origin
		var o := dau + ma_bo.global_basis.z * maxf(0.7 - t * 0.5, 0.32) + Vector3(randf() - 0.5, randf() - 0.5, 0) * 0.025
		cam.global_position = cam.global_position.lerp(o, 1.0 - exp(-14.0 * dt))
		cam.look_at(dau)
		pha.visible = false
		if t > 0.1 and cam.get_child_count() == 0:
			var l := OmniLight3D.new()
			l.omni_range = 2.5
			l.light_energy = 0.9
			cam.add_child(l)
		if t > 1.6:
			trang_thai = "het"
			chuyen.emit("thua")
			man.color = Color(0, 0, 0, 0.93)
			chu_man.text = tr("GIAO HÀNG THẤT BẠI  ★☆☆☆☆\n\nCơm nguội rồi. Shipper cũng vậy.\n\nNhấn R để chạy lại (giữ số đơn đã giao)")
	# bảy bóng đèn dời theo chỗ gần nhất
	den_cho -= dt
	if den_cho <= 0.0:
		den_cho = 0.25
		var truoc := vi_tri - xe.global_basis.z * 9.0
		cot.sort_custom(func(a, b): return a[0].distance_squared_to(truoc) < b[0].distance_squared_to(truoc))
		for k in den.size():
			den[k].position = cot[k][0]
			den[k].light_color = cot[k][1]
			den[k].light_energy = cot[k][2]
	guong_cam.global_position = xe.global_transform * Vector3(0, 1.42, 0.1)
	guong_cam.global_rotation = Vector3(-0.07, quay + PI, 0)
	var dich: Vector3 = DON[da_giao][2]
	var cach := int(Vector2(dich.x - vi_tri.x, dich.z - vi_tri.z).length())
	cot_dich.visible = cach > 5          # đứng trong cột sáng thì cả màn hình ám xanh
	var bd: Label3D = xe.get_node("ban_do")
	var lech := wrapf(atan2(-(dich.x - vi_tri.x), -(dich.z - vi_tri.z)) - quay, -PI, PI)
	bd.text = "%s\n%d m" % ["▲" if absf(lech) < 0.5 else ("▼" if absf(lech) > 2.4 else ("◀" if lech > 0 else "▶")), cach]
	var d: Array = DON[da_giao]
	chu_don.text = tr("ĐƠN %d/4   ·   %s\n→ %s\nCòn %d m      %d km/h") % [da_giao + 1, tr(d[0]), tr(d[1]), cach, int(absf(v) * 3.6)]
	chu_don.get_parent().visible = trang_thai == "chay"
	ban_do.visible = trang_thai == "chay"
	ban_do.queue_redraw()


func _ve_ban_do() -> void:
	var tl := 0.62                                     # điểm ảnh mỗi mét
	var doi := func(o: Vector3) -> Vector2: return Vector2(105, 172) + Vector2(o.x, o.z + 100.0) * tl * 0.9
	ban_do.draw_rect(Rect2(0, 0, 210, 270), Color(0.03, 0.05, 0.07, 0.82))
	var mau := {"hem": Color(0.55, 0.5, 0.4), "neon": Color(0.9, 0.3, 0.6), "cho": Color(0.95, 0.7, 0.2), "cau": Color(0.3, 0.6, 0.95), "mo": Color(0.45, 0.7, 0.5)}
	for d: Array in DOAN:
		ban_do.draw_line(doi.call(_nut(d[0], d[1])), doi.call(_nut(d[2], d[3])), mau[d[4]], 5.0)
	ban_do.draw_line(doi.call(_nut(1, 2)), doi.call(Vector3(0, 0, -248)), mau.hem, 5.0)
	var dich: Vector3 = DON[da_giao][2]
	ban_do.draw_circle(doi.call(dich), 7.0 + sin(gio * 5.0) * 1.5, Color(0.3, 1.0, 0.6))
	var o: Vector2 = doi.call(vi_tri)
	var h := Vector2(-sin(quay), -cos(quay))
	var p := Vector2(-h.y, h.x)
	ban_do.draw_colored_polygon(PackedVector2Array([o + h * 10, o - h * 6 + p * 6, o - h * 6 - p * 6]), Color.WHITE)
	var khu := khu_tai(vi_tri)
	ban_do.draw_string(ThemeDB.fallback_font, Vector2(8, 262), TEN_KHU.get(khu, tr("Ngã tư")), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0.85, 0.95, 0.9))
