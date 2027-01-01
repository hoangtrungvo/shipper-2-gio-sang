extends Node3D
## Dựng 10 nơi mới: đường nhánh có rào và đèn, cổng mang tên, sân với cảnh riêng của từng nơi.

const DonHang := preload("res://them/don_hang.gd")
const NUA_R := 11.0              # nửa bề ngang sân chạy được
const NUA_F := 14.0              # nửa bề sâu
# mặt nền mỗi nơi, và đồ vứt quanh sân
const LOAI_NEN := {"vien": "nen_be", "hom": "nen_dat", "ben": "nen_van", "benxe": "nen_nhua", "xang": "nen_be", "tro": "nen_dat",
	"cvien": "nen_nhua", "ray": "nen_dat", "chua": "nen_gach", "truong": "nen_gach"}
const VUT := {"vien": ["rac_giay", "rac_la", "co_dai"], "hom": ["rac_giay", "thung_go", "rac_la", "co_dai"], "ben": ["thung_go", "rac_giay"],
	"benxe": ["rac_giay", "rac_giay", "thung_go", "chong_lop"], "xang": ["chong_lop", "rac_giay", "co_dai", "co_dai"], "tro": ["rac_giay", "thung_go", "co_dai"],
	"cvien": ["rac_la", "rac_giay", "co_dai", "co_dai", "chong_lop"], "ray": ["co_dai", "co_dai", "thung_go", "rac_la"], "chua": ["rac_la", "rac_la", "co_dai", "co_dai"],
	"truong": ["rac_la", "rac_giay", "co_dai"]}
# màu mặt sân, màu đất quanh, khu mượn màu trên bản đồ
const NEN := {"vien": [Color(1.5, 1.6, 1.7), Color(0.06, 0.08, 0.09), "cau"], "hom": [Color(1.2, 1.0, 0.85), Color(0.05, 0.04, 0.03), "cho"],
	"ben": [Color(1.5, 1.0, 0.65), Color(0.015, 0.045, 0.07), "cau"], "benxe": [Color(1.1, 1.1, 1.1), Color(0.05, 0.05, 0.05), "cho"],
	"xang": [Color(1.3, 1.25, 1.2), Color(0.045, 0.04, 0.035), "neon"], "tro": [Color(1.2, 1.05, 0.9), Color(0.05, 0.045, 0.035), "hem"],
	"cvien": [Color(1.0, 0.9, 1.2), Color(0.035, 0.03, 0.05), "neon"], "ray": [Color(0.8, 0.75, 0.65), Color(0.045, 0.035, 0.028), "mo"],
	"chua": [Color(0.85, 1.05, 0.75), Color(0.03, 0.05, 0.03), "mo"], "truong": [Color(1.7, 1.25, 0.9), Color(0.05, 0.045, 0.03), "hem"]}
# [món, ngang, sâu, mặt (0 ra cổng, 1 quay sang trái, -1 sang phải), cao]  — món bắt đầu bằng "@" lấy từ đồ phố
const BAY := {
	"vien": [["bv_nha", 0, 24, 0], ["bv_xe", 13.5, 6, 1], ["bv_ghe", -13, -4, -1], ["bv_ghe", -13, 3, -1], ["bv_ghe", 13, -6, 1], ["@cay", -15, 12, 0], ["@cay", 15, 13, 0]],
	"hom": [["tiem_hom", -15.5, -6, -1], ["tiem_hom", -15.5, 5, -1], ["tiem_hom", 15.5, -6, 1], ["tiem_hom", 15.5, 5, 1], ["tiem_hom", 0, 19, 0],
		["quan_tai", -12.4, -1, -1], ["quan_tai", 12.4, 10, 1], ["vong_hoa", -12, 10, -1], ["vong_hoa", 12, -10, 1], ["vong_hoa", -5, 15, 0], ["vong_hoa", 5, 15, 0], ["@vang_ma", 12, 0, 0]],
	"ben": [["choi", 14, 4, 1], ["ghe", -12.6, -7, 0, -0.35], ["ghe", -13.4, 3, 1, -0.35], ["ghe", 4, 19, 1, -0.35], ["ghe", -8, 22, 0, -0.35],
		["dua_nuoc", -18, -12, 0, -0.5], ["dua_nuoc", -20, 12, 0, -0.5], ["dua_nuoc", 18, 14, 0, -0.5], ["dua_nuoc", 17, -12, 0, -0.5], ["dua_nuoc", 12, 24, 0, -0.5], ["dua_nuoc", -15, 22, 0, -0.5],
		["rao", -8, 14.6, 0], ["rao", 8, 14.6, 0], ["lu", 12.5, -3, 0],
		["coc", -11.6, -12, 0], ["coc", -11.6, -2, 0], ["coc", -11.6, 9, 0], ["coc", -8, 14, 0], ["coc", 0, 14, 0], ["coc", 8, 14, 0], ["coc", 11.6, 9, 0], ["coc", 11.6, -11, 0]],
	"benxe": [["xe_khach", -14, -5, -1], ["xe_khach", -14, 8, -1], ["xe_khach", 5, 19, 1], ["nha_cho", 13.5, -4, 1], ["nha_cho", 13.5, 6, 1], ["@sap", -6, 16, 0], ["@thung_rac", 12, 12, 0]],
	"xang": [["mai_xang", -13, 2, -1], ["tru_bom", -13, -1, -1], ["tru_bom", -13, 5, -1], ["nha_xang", 15, 2, 1], ["bv_xe", 4, 18, 1], ["@thung_rac", 12.5, -8, 0], ["@cay", 14, 14, 0]],
	"tro": [["tro_day", -14, -6, -1], ["tro_day", -14, 7.5, -1], ["tro_day", 14, -6, 1], ["tro_day", 14, 7.5, 1], ["tro_day", 0, 18, 0],
		["tro_phoi", -12, 1, -1], ["tro_phoi", 12, 1, 1], ["tro_phoi", -7, 15, 0], ["lu", 12, -12, 1], ["lu", -12, 12, -1], ["@xe_do", 11.8, 8, 1], ["@xe_xanh", -11.8, -9, -1]],
	"cvien": [["du_quay", 0, 24, 0], ["ngua_go", -15.5, 0, -1], ["cau_truot", 13.5, -6, 1], ["xich_du", 13.5, 5, 1], ["@sap", -13, -11, -1], ["@cay", 15, 14, 0]],
	"ray": [["ray", -14, -10, 0], ["ray", -14, 0, 0], ["ray", -14, 10, 0], ["tau", -14, 4, 0], ["nha_ga", 15, 2, 1], ["chan_tau", -10.5, -13, 0], ["chan_tau", 11.5, -13, 0],
		["ray", 0, 18, 1], ["ray", -10.4, 18, 1], ["ray", 10.4, 18, 1], ["tau", 6, 18, 1], ["bv_ghe", 12, 9, 1]],
	"chua": [["tam_quan", 0, -15.5, 0], ["chua", 0, 21, 0], ["thap", -14, -8, -1], ["thap", -15, 0, -1], ["thap", -14, 8, -1], ["thap", 14, 8, 1], ["tuong_da", 13, -2, 1], ["tuong_da", 13, -8, 1],
		["@cay_da", 16, 12, 0], ["@mo_0", -13, 13, 0], ["@vang_ma", -6, 15.5, 0]],
	"truong": [["truong", 0, 20, 0], ["cot_co", -8, 15.5, 0], ["xich_du", -13.5, -5, -1], ["cau_truot", -13, 5, -1], ["bv_ghe", 13, -5, 1], ["bv_ghe", 13, 4, 1], ["@cay_da", 17, 10, 0], ["@cay", -15, 12, 0]],
}
# [ngang, sâu, cao, màu, mạnh]
const DEN := {
	"vien": [[0, 19, 5, Color(0.6, 0.9, 1.0), 3.0], [11, 6, 2.6, Color(1.0, 0.15, 0.1), 2.0], [-11, 0, 4, Color(0.75, 0.9, 1.0), 2.0]],
	"hom": [[-12, -6, 3, Color(1.0, 0.6, 0.2), 2.2], [12, 5, 3, Color(1.0, 0.6, 0.2), 2.2], [0, 14, 3, Color(1.0, 0.25, 0.12), 2.4]],
	"ben": [[12, 2, 2.2, Color(1.0, 0.35, 0.15), 2.4], [-11, -4, 3, Color(0.4, 0.7, 1.0), 2.0], [0, 16, 3, Color(0.4, 0.8, 0.9), 2.2]],
	"benxe": [[-11, -2, 4, Color(1.0, 0.72, 0.35), 2.4], [11, 1, 3, Color(0.8, 0.95, 1.0), 2.2], [4, 14, 4, Color(1.0, 0.72, 0.35), 2.2]],
	"xang": [[-11, -1, 3.8, Color(0.85, 1.0, 0.95), 3.0], [-11, 5, 3.8, Color(0.85, 1.0, 0.95), 2.0], [12, 2, 2.5, Color(0.6, 0.85, 1.0), 2.0]],
	"tro": [[-11, -6, 2.5, Color(1.0, 0.7, 0.35), 2.0], [11, 7, 2.5, Color(1.0, 0.7, 0.35), 2.0], [0, 14, 3, Color(1.0, 0.75, 0.4), 2.0]],
	"cvien": [[0, 19, 5, Color(0.9, 0.3, 1.0), 3.2], [-11, 0, 3, Color(1.0, 0.7, 0.25), 2.4], [11, 0, 3, Color(0.3, 0.9, 1.0), 1.6]],
	"ray": [[-11, 2, 3.5, Color(1.0, 0.7, 0.3), 2.0], [12, 2, 3.5, Color(1.0, 0.8, 0.5), 2.2], [-10, -12, 2, Color(1.0, 0.1, 0.05), 2.0]],
	"chua": [[0, 15, 3.5, Color(1.0, 0.55, 0.2), 2.6], [-11, -6, 3, Color(0.45, 0.8, 0.7), 2.0], [11, -4, 3, Color(0.45, 0.8, 0.7), 1.8]],
	"truong": [[-8, 13, 4, Color(0.65, 0.8, 1.0), 2.6], [8, 13, 4, Color(0.65, 0.8, 1.0), 2.4], [-11, -4, 3, Color(1.0, 0.75, 0.4), 1.6]],
}

var game: Node3D
var kho: Dictionary = {}


func _ready() -> void:
	var g: Node = (load("res://mo_hinh/vung.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		kho[String(mi.name)] = mi.duplicate()
	g.free()
	var en := Translation.new()
	en.locale = "en"
	for m: Array in [["Bệnh viện", "Hospital"], ["Trại hòm", "Coffin row"], ["Bến đò", "Ferry"], ["Bến xe", "Bus stop"], ["Cây xăng", "Gas station"],
			["Xóm trọ", "Lodgings"], ["Hội chợ", "Funfair"], ["Ga xép", "Halt"], ["Chùa hoang", "Pagoda"], ["Trường cũ", "Old school"]]:
		en.add_message(m[0], m[1])
	TranslationServer.add_translation(en)
	var ban_do: Node
	for n in game.phan:
		if n.get_script().resource_path.ends_with("ban_do.gd"):
			ban_do = n
	for v: Array in DonHang.VUNG:
		var khu: String = v[0]
		var n: Vector3 = game._nut(v[1], v[2])
		var h := Vector3(v[3], 0, -v[4])
		_dung(khu, n, h, v[5])
		if ban_do:
			var c := n + h * DonHang.XA
			ban_do.canh.append([Vector2(n.x, n.z), Vector2(c.x, c.z), NEN[khu][2]])


func _exit_tree() -> void:
	for n in kho.values():
		n.free()


func _mon(ten: String, o: Vector3, xoay: float, xa := 120.0) -> void:
	if ten.begins_with("@"):
		game._mon(ten.substr(1), o, xoay, 80.0)
		return
	var n: MeshInstance3D = kho[ten].duplicate()
	add_child(n)
	n.position = o
	n.rotation = Vector3(0, xoay, 0)
	n.visibility_range_end = xa


# hộp chữ nhật đặt theo hai trục của nơi đó
func _san(giua: Vector3, h: Vector3, rong: float, sau: float, vl: Material) -> void:
	var doc := absf(h.z) > 0.5
	game._khoi(Vector3(rong if doc else sau, 0.1, sau if doc else rong), giua, vl, 140.0)


func _dung(khu: String, n: Vector3, h: Vector3, ten: String) -> void:
	var r := Vector3(-h.z, 0, h.x)
	var c := n + h * DonHang.XA
	var w: float = game.RONG[khu]
	var ra := atan2(-h.x, -h.z)           # mặt quay ra phía cổng
	var mat: StandardMaterial3D = game._mau(Color(0.85, 0.85, 0.9) if LOAI_NEN[khu] == "nen_gach" else Color(1.4, 1.4, 1.4), 0.6)
	mat.albedo_texture = load("res://tex_game/vung/%s.jpg" % LOAI_NEN[khu])
	mat.uv1_triplanar = true
	mat.uv1_world_triplanar = true
	mat.uv1_scale = Vector3.ONE * 0.25
	var dat: StandardMaterial3D = game._mau(NEN[khu][1], 0.08 if khu == "ben" else 0.95, 0.6 if khu == "ben" else 0.0)
	var thap := -0.45 if khu == "ben" else -0.56
	_san(n + h * 50.0 + Vector3(0, thap - (0.004 if khu == "ben" else 0.0), 0), h, 26.0, 88.0, dat)
	_san(c + h * 8.0 + Vector3(0, thap, 0), h, 54.0, 56.0, dat)
	_san(n + h * 46.0 + Vector3(0, -0.05, 0), h, w, DonHang.XA - 20.0, mat)
	if khu == "ben":                       # bến là sàn gỗ trên nước, không lát lấn ra sông
		_san(c + Vector3(0, -0.052, 0), h, NUA_R * 2 + 3.0, NUA_F * 2 + 2.0, mat)
	else:                                  # lát tới tận chân nhà
		_san(c + h * 5.0 + Vector3(0, -0.052, 0), h, 33.0, NUA_F * 2 + 13.0, mat)
	# vùng chạy được: đường nhánh và sân
	var a := n + h * 6.0
	var b := c - h * (NUA_F - 1.0)
	game.duong_di.append([_khung(a - r * w / 2, b + r * w / 2), khu])
	game.duong_di.append([_khung(c - h * NUA_F - r * NUA_R, c + h * NUA_F + r * NUA_R), khu])
	# rào, cột đèn dọc đường
	var ngang := atan2(r.x, r.z)
	var s := 12.0
	while s < DonHang.XA - 18.0:
		for ben: float in [-1.0, 1.0]:
			_mon("rao", n + h * s + r * ben * (w / 2 + 1.4), ngang, 55.0)
		s += 4.2
	var k := 0
	s = 16.0
	while s < DonHang.XA - 22.0:
		var ben := 1.0 if k % 2 == 0 else -1.0
		var o := n + h * s + r * ben * (w / 2 + 0.5)
		game._mon("cot_dien", o, atan2(r.z * ben, -r.x * ben), 70.0)
		game.cot.append([o - r * ben * 1.0 + Vector3(0, 5.1, 0), Color(1.0, 0.68, 0.34), 2.0])
		s += 20.0
		k += 1
	# cổng ghi tên
	var cong := c - h * (NUA_F + 4.0)
	_mon("cong_vao", cong, ra)
	var chu := Label3D.new()
	chu.text = ten
	chu.font_size = 96
	chu.pixel_size = 0.0075
	chu.modulate = Color(1.0, 0.84, 0.55)
	chu.outline_size = 14
	chu.position = cong - h * 0.16 + Vector3(0, 4.7, 0)
	chu.rotation.y = ra
	chu.visibility_range_end = 110.0
	add_child(chu)
	game.cot.append([cong - h * 2.0 + Vector3(0, 3.6, 0), Color(1.0, 0.6, 0.3), 1.8])
	# cảnh riêng
	for m: Array in BAY[khu]:
		var o := c + r * float(m[1]) + h * float(m[2])
		o.y = float(m[4]) if m.size() > 4 else 0.0
		var mat_quay := -h if m[3] == 0 else -r * float(m[3])
		_mon(m[0], o, atan2(mat_quay.x, mat_quay.z))
	_rai(khu, c, h, r)
	for d: Array in DEN[khu]:
		game.cot.append([c + r * float(d[0]) + h * float(d[1]) + Vector3(0, d[2], 0), d[3], float(d[4]) * 1.5])
	# một bóng hắt rộng cho cả sân, đi xa thì tắt nên không tốn
	var l := OmniLight3D.new()
	l.position = c + h * 6.0 + Vector3(0, 11.0, 0)
	l.light_color = (DEN[khu][0][3] as Color).lerp(Color(0.65, 0.75, 0.95), 0.6)
	l.light_energy = 2.6 if khu == "ben" else 1.8
	l.omni_range = 32.0
	l.omni_attenuation = 0.7
	l.distance_fade_enabled = true
	l.distance_fade_begin = 55.0
	l.distance_fade_length = 20.0
	add_child(l)


# rác, lá, cỏ: dẹt thì nằm cả trong sân, cao thì chỉ ngoài mép chạy xe
func _rai(khu: String, c: Vector3, h: Vector3, r: Vector3) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = khu.hash()
	var loai: Array = VUT[khu]
	for i in 34:
		var ten: String = loai[i % loai.size()]
		var ben := 1.0 if rng.randf() < 0.5 else -1.0
		var x := ben * rng.randf_range(NUA_R + 0.7, NUA_R + 2.2)
		var z := rng.randf_range(-NUA_F, NUA_F + 3.0)
		if ten.begins_with("rac"):
			x = rng.randf_range(-NUA_R, NUA_R)
		elif i % 4 == 0:                      # một ít ở cuối sân
			x = rng.randf_range(-NUA_R, NUA_R)
			z = rng.randf_range(NUA_F + 0.8, NUA_F + 2.5)
		_mon(ten, c + r * x + h * z, rng.randf() * TAU, 45.0)
	# rác dọc đường vào
	for i in 14:
		var ten := "rac_la" if i % 2 == 0 else "co_dai"
		var ben := 1.0 if i % 4 < 2 else -1.0
		var w: float = game.RONG[khu]
		_mon(ten, c - h * rng.randf_range(20.0, 80.0) + r * ben * (w / 2 + (0.2 if ten == "rac_la" else 0.8)), rng.randf() * TAU, 35.0)


func _khung(a: Vector3, b: Vector3) -> Rect2:
	return Rect2(minf(a.x, b.x), minf(a.z, b.z), absf(a.x - b.x), absf(a.z - b.z))
