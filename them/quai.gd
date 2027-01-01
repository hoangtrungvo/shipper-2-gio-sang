extends Node3D
## Quái, ma lang thang và người khuya trên phố. Hai con đuổi được (ma lai, chó mực), còn lại chỉ hù.

const LOI := {
	# người khuya: câu nói khi chạy ngang
	"ba_gia": ["Đốt cho tụi nó ấm, rồi nó không theo mình.", "Burn some for them, and they won't follow you."],
	"ong_say": ["Ợ... hồi nãy tao thấy cái đầu bay ngang, mày tin hông?", "Hic... I saw a head fly past. Believe me?"],
	"be_ve_so": ["Chú mua giùm con tờ cuối đi chú.", "Buy my last ticket, mister."],
	"xe_om": ["Khò... khò... cuốc đó tui không chạy đâu...", "Zzz... I'm not taking that fare..."],
	"chi_ganh": ["Khuya rồi, thấy ai kêu tên thì đừng dạ nghen em.", "It's late. If someone calls your name, don't answer."],
	# quái, ma
	"ma_lai": ["Có cái đầu bay kéo ruột theo! CHẠY!", "A flying head trailing its innards! RIDE!"],
	"cho_ma": ["Chó mực mắt đỏ. Đừng để nó đuổi kịp!", "A black dog with red eyes. Don't let it catch you!"],
	"khong_dau": ["Người đó... tìm cái đầu ở đâu thế?", "That person... is looking for their head?"],
	"hinh_nhan": ["Hình nhân giấy đứng giữa đường. Nó vừa quay mặt.", "A paper effigy in the road. It just turned its face."],
	"bong_den": ["Cái bóng cao quá mái hiên.", "A shadow taller than the awnings."],
	"cao_keu": ["Có người ngó xuống từ trên mái... người gì cao vậy?", "Someone looks down over the roofs... how tall is that?"],
	"tre_con": ["Đứa nhỏ chạy ngang đầu xe. Không có tiếng chân.", "A child darts past your wheel. No footsteps."],
	"ma_da": ["Dưới cầu có người ướt sũng trèo lên.", "Someone dripping wet climbs over the railing."],
	"ma_troi": ["Lửa xanh bay là là theo xe.", "Blue fire drifts alongside you."],
}
const NGUOI := ["ba_gia", "ong_say", "be_ve_so", "xe_om", "chi_ganh"]
const QUAI := ["ma_lai", "khong_dau", "hinh_nhan", "cho_ma", "bong_den", "cao_keu", "tre_con", "ma_da", "ma_troi"]

var game: Node3D
var kho: Dictionary = {}
var nguoi: Array = []           # [node, tên, đã nói]
var con: Node3D                 # con đang xuất hiện
var ten := ""
var song := 0.0
var cho := 14.0
var tui: Array = []             # còn chưa gặp trong lượt này
var h0 := Vector3.FORWARD       # hướng xe lúc nó hiện
var goc := Vector3.ZERO
var t := 0.0
var nhac_t := 0.0
var den: OmniLight3D            # ánh lạnh hắt lên con đang hiện, không thì chìm mất trong đêm


func _ready() -> void:
	var tr_en := Translation.new()
	tr_en.locale = "en"
	for k: String in LOI:
		tr_en.add_message(LOI[k][0], LOI[k][1])
	TranslationServer.add_translation(tr_en)
	var g: Node = (load("res://mo_hinh/quai.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		kho[String(mi.name)] = mi.duplicate()
	g.free()
	_rai_nguoi()
	den = OmniLight3D.new()
	den.light_color = Color(0.55, 0.85, 0.75)
	den.omni_range = 5.5
	den.visible = false
	add_child(den)


func _exit_tree() -> void:
	for n in kho.values():
		n.free()


func _mon(mon: String, o: Vector3, xoay := 0.0, xa := 60.0) -> MeshInstance3D:
	var n: MeshInstance3D = kho[mon].duplicate()
	add_child(n)
	n.position = o
	n.rotation.y = xoay
	n.visibility_range_end = xa
	return n


# mỗi người khuya đứng ở vài đoạn đường, sát lề
func _rai_nguoi() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var i := 0
	for d: Array in game.DOAN:
		var a: Vector3 = game._nut(d[0], d[1])
		var b: Vector3 = game._nut(d[2], d[3])
		var doc := (b - a).normalized()
		var ngang := Vector3(-doc.z, 0, doc.x)
		for k: float in [0.2, 0.52, 0.83]:
			if rng.randf() > 0.55 or d[4] == "cau":
				continue
			var ben := 1.0 if rng.randf() < 0.5 else -1.0
			var loai: String = NGUOI[i % NGUOI.size()]
			i += 1
			var o: Vector3 = a.lerp(b, k) + ngang * ben * (game.RONG[d[4]] / 2.0 + 0.15)
			var vao := -ngang * ben
			nguoi.append([_mon(loai, o, atan2(vao.x, vao.z), 55.0), loai, false])
			if loai == "ba_gia":
				var l := OmniLight3D.new()
				l.position = o + vao * 0.8 + Vector3(0, 0.5, 0)
				l.light_color = Color(1.0, 0.45, 0.1)
				l.light_energy = 1.2
				l.omni_range = 3.5
				l.distance_fade_enabled = true
				l.distance_fade_begin = 25.0
				l.distance_fade_length = 10.0
				add_child(l)


func _hien() -> void:
	var h: Vector3 = -game.xe.global_basis.z
	var ngang := Vector3(-h.z, 0, h.x)
	if tui.is_empty():
		tui = QUAI.duplicate()
		tui.shuffle()
	var chon := ""
	var khu: String = game.khu_tai(game.vi_tri)
	for q: String in tui:
		if q != "ma_da" or khu == "cau" or khu == "ben":
			chon = q
			break
	if chon == "":
		return
	var sau := chon in ["ma_lai", "cho_ma"]
	var o: Vector3 = game.vi_tri + (-h * 11.0 if sau else h * (17.0 if chon != "tre_con" else 10.0))
	if not game._tren_duong(o):
		return                  # chỗ đó không phải đường, lát thử lại
	tui.erase(chon)
	ten = chon
	h0 = h
	goc = o
	song = 0.0
	match ten:
		"cao_keu":
			con = _mon("bong_den", o + ngang * (game.RONG.get(khu, 7.0) / 2.0 - 0.9), 0.0, 90.0)
			con.scale = Vector3(1.8, 2.5, 1.8)
		"tre_con":
			goc = o - ngang * 4.5
			con = _mon("be_ve_so", goc)
		"ma_da":
			con = _mon("khong_dau", o + ngang * 3.6)
		"ma_troi":
			con = Node3D.new()
			add_child(con)
			con.position = o
			var vl := StandardMaterial3D.new()
			vl.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			vl.albedo_color = Color(0.35, 0.85, 1.0)
			var s := SphereMesh.new()
			s.radius = 0.09
			s.height = 0.22
			for i in 5:
				var mi := MeshInstance3D.new()
				mi.mesh = s
				mi.material_override = vl
				con.add_child(mi)
			var l := OmniLight3D.new()
			l.light_color = Color(0.25, 0.7, 1.0)
			l.light_energy = 2.0
			l.omni_range = 6.0
			con.add_child(l)
		_:
			con = _mon(ten, o, 0.0, 70.0)
	game.keu("ru", randf_range(0.8, 1.5))
	game.loi(tr(LOI[ten][0]), 3.0)


func _xoa() -> void:
	if con:
		con.queue_free()
		den.visible = false
		con = null
	ten = ""
	cho = randf_range(16.0, 30.0)


func _chay_quai(dt: float) -> void:
	song += dt
	var toi: Vector3 = game.vi_tri - con.position
	var xa := Vector2(toi.x, toi.z).length()
	var ngang := Vector3(-h0.z, 0, h0.x)
	var quay := atan2(toi.x, toi.z)
	var cao := 4.5 if ten == "cao_keu" else 2.1
	den.visible = ten != "ma_troi"
	var truoc := Vector3(toi.x, 0, toi.z).normalized() * 1.6
	if ten in ["bong_den", "cao_keu"]:      # thân đen: đèn đặt sau lưng cho nổi bóng
		truoc *= -1.4
		cao *= 0.5
	den.position = con.position + truoc + Vector3(0, cao, 0)
	den.light_energy = 3.0 * (0.75 + 0.25 * sin(t * 17.0) * sin(t * 5.3))   # chập chờn
	den.omni_range = 9.0 if ten == "cao_keu" else 5.5
	match ten:
		"ma_lai", "cho_ma":
			var toc := 6.4 if ten == "ma_lai" else 7.2
			if song > 1.0:
				con.position += Vector3(toi.x, 0, toi.z).normalized() * toc * dt
			con.position.y = 1.5 + sin(t * 5.0) * 0.18 if ten == "ma_lai" else absf(sin(t * 11.0)) * 0.14
			con.rotation.y = quay
			nhac_t -= dt
			if nhac_t <= 0.0:
				nhac_t = 0.35
				game.keu("lach", randf_range(0.5, 0.9))
			if xa < 1.5 and song > 1.5:
				_bi_bat()
				return
			if song > 13.0 or xa > 28.0:
				game.loi(tr("Thoát rồi."), 2.0)
				_xoa()
			return
		"khong_dau":
			con.position += ngang * sin(t * 0.8) * 0.4 * dt
			con.rotation.y = quay + PI            # quay lưng... không đầu
		"hinh_nhan":
			con.rotation.y = quay if xa < 16.0 else 0.0
			con.position.y = absf(sin(t * 3.0)) * 0.03
		"bong_den", "cao_keu":
			con.rotation.y = quay
			if xa < (11.0 if ten == "bong_den" else 14.0):
				con.scale.y *= 1.0 - 2.5 * dt      # tan dần xuống đất
		"tre_con":
			con.position = goc + ngang * minf(song * 7.0, 9.0)
			con.position.y = absf(sin(t * 14.0)) * 0.08
			con.rotation.y = atan2(ngang.x, ngang.z)
		"ma_da":
			con.position.y = lerpf(-1.4, 0.0, minf(song / 2.5, 1.0))
			con.rotation.y = quay
		"ma_troi":
			con.position = con.position.lerp(game.vi_tri + h0 * 6.0 + ngang * sin(t * 1.7) * 2.6, dt * 1.2)
			for i in 5:
				var b: Node3D = con.get_child(i)
				b.position = Vector3(sin(t * 3.0 + i * 1.3) * 0.5, 1.2 + sin(t * 4.0 + i) * 0.35, cos(t * 2.3 + i * 1.3) * 0.5)
	if song > 9.0 or xa > 45.0 or (xa < 3.0 and ten != "ma_troi") or (ten == "tre_con" and song > 1.4) or con.scale.y < 0.25:
		_xoa()


func _bi_bat() -> void:
	con.visible = false
	game._bat()             # dùng lại cú vồ mặt của con ma bò
	_xoa()


func _process(dt: float) -> void:
	t += dt
	if game.trang_thai != "chay":
		return
	for n: Array in nguoi:
		var d: float = n[0].position.distance_to(game.vi_tri)
		if d < 7.0 and not n[2] and game.chu_loi.text == "" and con == null:
			n[2] = true
			game.loi("\"" + tr(LOI[n[1]][0]) + "\"", 3.5)
		elif d > 40.0:
			n[2] = false
		if n[1] == "ong_say" and d < 55.0:
			n[0].rotation.z = sin(t * 1.4) * 0.12
	if con:
		_chay_quai(dt)
		return
	# chỉ hiện khi phố đang yên: không chạy trốn, không chở ai, chưa tới gần chỗ giao
	var dich: Vector3 = game.DON[game.da_giao][2]
	if game.su_kien != "" or game.ma_dung.visible or absf(game.v) < 4.0 or dich.distance_to(game.vi_tri) < 45.0:
		return
	cho -= dt
	if cho <= 0.0:
		cho = 2.0
		_hien()
