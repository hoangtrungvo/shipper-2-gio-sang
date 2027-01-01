extends Node3D
## Phố đông: xe chạy trên đường, người bán / người đi bộ khuya, chó rượt ở hẻm, mưa.
## Không thêm đèn nào (thành phố đã dùng 7), mọi thứ sáng được là nhờ vật liệu tự sáng.

const LAN := {"hem": 1.75, "neon": 3.0, "cho": 2.0, "cau": 2.1, "mo": 1.9}   # lệch phải tính từ tim đường
# loại xe: [tên mẫu, nửa rộng, nửa dài, tốc độ]
const LOAI := [["xm_0", 0.3, 0.9, 7.5], ["xm_1", 0.3, 0.9, 6.0], ["xm_2", 0.3, 0.95, 8.0],
	["xe_hoi", 0.83, 1.95, 6.5], ["ba_gac", 0.68, 1.35, 4.0], ["xm_1", 0.3, 0.9, 7.0]]

# chỗ của "đơn ma": tới lượt đơn nào thì xe không chạy vào đoạn đó (khách đứng ngay lòng đường)
const DOAN_DON := {0: [Vector2i(0, 0), Vector2i(1, 0)], 2: [Vector2i(0, 1), Vector2i(0, 2)]}

var game: Node

var kho: Dictionary = {}
var xe_co: Array = []       # mỗi xe là một Dictionary
var di_bo: Array = []
var cho: Array = []
var ke := {}                # nút -> các nút kề
var khu_doan := {}          # "a|b" -> khu
var mien := 0.0             # vừa đụng thì được tha vài giây
var gio := 0.0
var rng := RandomNumberGenerator.new()
var mua: ShaderMaterial
var tieng_sua: AudioStreamWAV
var loa_sua: AudioStreamPlayer
var vl_mo: StandardMaterial3D
var vl_sang: StandardMaterial3D


func _ready() -> void:
	rng.seed = 2027
	vl_mo = StandardMaterial3D.new()
	vl_mo.vertex_color_use_as_albedo = true
	vl_mo.roughness = 0.75
	vl_sang = StandardMaterial3D.new()
	vl_sang.vertex_color_use_as_albedo = true
	vl_sang.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var g: Node = (load("res://mo_hinh/dong.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = mi.mesh
		for s in m.get_surface_count():
			var ten: String = m.surface_get_material(s).resource_name
			m.surface_set_material(s, vl_sang if ten == "dong_sang" else vl_mo)
		kho[String(mi.name)] = m
	g.free()
	for d: Array in game.DOAN:
		var a := Vector2i(d[0], d[1])
		var b := Vector2i(d[2], d[3])
		ke.get_or_add(a, []).append(b)
		ke.get_or_add(b, []).append(a)
		khu_doan[[a, b]] = d[4]
		khu_doan[[b, a]] = d[4]
	_dung_nguoi()
	_dung_cho()
	_dung_xe()
	_dung_mua()
	tieng_sua = _am_sua()
	loa_sua = AudioStreamPlayer.new()
	loa_sua.stream = tieng_sua
	add_child(loa_sua)
	game.chuyen.connect(_nghe)


func _mon(ten: String, cha: Node3D, o := Vector3.ZERO, xa := 55.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = kho[ten]
	mi.position = o
	mi.visibility_range_end = xa
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cha.add_child(mi)
	return mi


func _nhom(o: Vector3, q := 0.0) -> Node3D:
	var n := Node3D.new()
	n.position = o
	n.rotation.y = q
	add_child(n)
	return n


# ---------------------------------------------------------------- người

func _dung_nguoi() -> void:
	# xe hàng rong ở góc ngã tư, mặt bán quay vào giữa đường
	var k := 0
	# [nút, góc x, góc z]: góc trống, né đèn giao thông, đống vàng mã và nhà chặn rìa
	for c in [[Vector2i(1, 0), 1, -1], [Vector2i(0, 0), 1, -1], [Vector2i(1, 1), 1, -1], [Vector2i(0, 1), 1, -1],
			[Vector2i(1, 2), 1, -1], [Vector2i(2, 2), -1, 1]]:
		var n: Vector3 = game._nut(c[0].x, c[0].y)
		var gx := float(c[1])
		var gz := float(c[2])
		var o := n + Vector3(gx * 6.9, 0, gz * 6.9)      # lùi hơn nữa là lẹm vào nhà góc phố
		var q := atan2(gx, gz)          # -Z của nhóm (mặt trước mẫu) chỉ về tâm ngã tư
		var nhom := _nhom(o, q)
		_mon("xe_hu_tieu" if k % 2 == 0 else "xe_banh_mi", nhom, Vector3.ZERO, 70.0)
		_mon("nguoi_%d" % (k % 2), nhom, Vector3(0.15, 0, 0.75))
		if k % 3 != 2:
			_mon("nguoi_2", nhom, Vector3(-1.5, 0, -0.1)).rotation.y = -0.5
		k += 1
	# người đứng, ngồi, đi dọc lề
	for d: Array in game.DOAN:
		var khu: String = d[4]
		if khu == "cau" or khu == "mo":
			continue
		var a: Vector3 = game._nut(d[0], d[1])
		var b: Vector3 = game._nut(d[2], d[3])
		var h := (b - a).normalized()
		var p := Vector3(-h.z, 0, h.x)
		var w: float = game.RONG[khu]
		var le := w / 2 + (1.25 if khu == "neon" else 0.45)
		# đoạn chợ có câu đố "người có bóng": không rắc thêm người; né luôn quán hủ tiếu
		if khu == "cho" and d[1] == 0 and d[3] == 0:
			continue
		for i in ({"hem": 2, "neon": 3, "cho": 5}[khu] as int):
			var ben := 1.0 if rng.randf() < 0.5 else -1.0
			var o := a + h * rng.randf_range(12.0, 106.0) + p * ben * le
			if o.distance_to(Vector3(65.5, 0, -124.6)) < 6.0:
				continue
			var loai := rng.randi() % 3
			if khu == "hem" and loai == 1:
				loai = 0                                # hẻm chật, khỏi che dù
			# quay mặt ra đường (mẫu nhìn về -Z)
			var q := atan2(p.x * ben, p.z * ben) + rng.randf_range(-0.6, 0.6)
			_mon("nguoi_%d" % loai, _nhom(o, q), Vector3.ZERO, 45.0)
		for i in ({"hem": 1, "neon": 2, "cho": 2}[khu] as int):
			var ben := 1.0 if i % 2 == 0 else -1.0
			var s0 := rng.randf_range(10.0, 70.0)
			var tu := a + h * s0 + p * ben * (w / 2 + (0.75 if khu == "neon" else 0.5))
			if khu == "neon" and d[0] == 1 and d[1] == 1 and ben * p.z < 0.0:
				continue                                # lề có quán hủ tiếu
			var nhom := _nhom(tu)
			_mon("di_%d" % (rng.randi() % 2), nhom, Vector3.ZERO, 45.0)
			var chan: Array = []
			for x: float in [-0.1, 0.1]:
				chan.append(_mon("chan", nhom, Vector3(x, 0.82, 0), 40.0))
			di_bo.append({"n": nhom, "a": tu, "b": tu + h * rng.randf_range(18.0, 36.0), "t": rng.randf(), "chieu": 1.0,
				"v": rng.randf_range(0.7, 1.2), "chan": chan})


func _buoc_nguoi(dt: float) -> void:
	for n: Dictionary in di_bo:
		var nhom: Node3D = n.n
		var a: Vector3 = n.a
		var b: Vector3 = n.b
		n.t += n.chieu * n.v * dt / a.distance_to(b)
		if n.t >= 1.0 or n.t <= 0.0:
			n.chieu = -n.chieu
			n.t = clampf(n.t, 0.0, 1.0)
		nhom.position = a.lerp(b, n.t)
		if nhom.position.distance_squared_to(game.vi_tri) > 2200.0:
			continue
		var h: Vector3 = (b - a) * n.chieu
		nhom.rotation.y = atan2(-h.x, -h.z)
		var buoc := sin(gio * n.v * 5.5) * 0.5
		n.chan[0].rotation.x = buoc
		n.chan[1].rotation.x = -buoc


# ---------------------------------------------------------------- xe chạy

func _den_sang() -> StandardMaterial3D:
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, 1))
	gr.set_color(1, Color(0, 0, 0, 1))
	var tx := GradientTexture2D.new()
	tx.gradient = gr
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.5)
	tx.fill_to = Vector2(1.0, 0.5)
	tx.width = 64
	tx.height = 64
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = tx
	m.albedo_color = Color(0.32, 0.27, 0.17)
	m.disable_fog = true
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	return m


func _dung_xe() -> void:
	var vl := _den_sang()
	for l: Array in LOAI:
		var nhom := _nhom(Vector3.ZERO)
		var mi := _mon(l[0], nhom, Vector3.ZERO, 95.0)
		# vệt đèn pha hắt xuống mặt đường
		var q := PlaneMesh.new()
		q.size = Vector2(2.6 if l[1] > 0.5 else 1.6, 5.0)
		var v := MeshInstance3D.new()
		v.mesh = q
		v.material_override = vl
		v.position = Vector3(0, 0.03, -float(l[2]) - 2.3)
		v.visibility_range_end = 60.0
		nhom.add_child(v)
		nhom.visible = false
		xe_co.append({"n": nhom, "mi": mi, "loai": l, "v": 0.0, "goc": Vector3.ZERO, "ne": 0.0, "cho_doi": 0.0,
			"tha": 0.0, "da_coi": false, "tu": Vector2i.ZERO, "den": Vector2i.ZERO, "diem": [], "song": false})
	# vài xe có sẵn gần chỗ xuất phát
	for x: Dictionary in xe_co:
		_tha_xe(x, 18.0, 90.0)


func _hai_dau(tu: Vector2i, den: Vector2i) -> Array:
	var a: Vector3 = game._nut(tu.x, tu.y)
	var b: Vector3 = game._nut(den.x, den.y)
	var h := (b - a).normalized()
	var lech: Vector3 = h.cross(Vector3.UP) * float(LAN[khu_doan[[tu, den]]])
	return [a + h * game.NGA + lech, b - h * game.NGA + lech]


func _cam(a: Vector2i, b: Vector2i) -> bool:
	var c: Array = DOAN_DON.get(game.da_giao, [])
	return not c.is_empty() and ((c[0] == a and c[1] == b) or (c[0] == b and c[1] == a))


func _tha_xe(x: Dictionary, gan: float, xa: float) -> void:
	for lan in 12:
		var d: Array = game.DOAN[rng.randi() % game.DOAN.size()]
		var tu := Vector2i(d[0], d[1])
		var den := Vector2i(d[2], d[3])
		if rng.randf() < 0.5:
			var tam := tu
			tu = den
			den = tam
		if _cam(tu, den):
			continue
		var dau := _hai_dau(tu, den)
		var o: Vector3 = (dau[0] as Vector3).lerp(dau[1], rng.randf())
		var cach := o.distance_to(game.vi_tri)
		if cach < gan or cach > xa:
			continue
		var chen := false
		for y: Dictionary in xe_co:
			if y.song and o.distance_to(y.goc) < 16.0:
				chen = true
		if chen:
			continue
		x.song = true
		x.tu = tu
		x.den = den
		x.goc = o
		x.diem = [dau[1]]
		x.v = x.loai[3]
		x.ne = 0.0
		x.cho_doi = 0.0
		x.da_coi = false
		var h: Vector3 = (dau[1] - o).normalized()
		x.n.position = o
		x.n.rotation.y = atan2(-h.x, -h.z)
		x.n.visible = true
		return


func _chang_moi(x: Dictionary) -> void:
	var chon: Array = (ke[x.den] as Array).duplicate()
	chon.erase(x.tu)
	chon = chon.filter(func(n): return not _cam(x.den, n))
	if chon.is_empty():
		chon = [x.tu]
	var moi: Vector2i = chon[rng.randi() % chon.size()]
	x.tu = x.den
	x.den = moi
	x.diem = _hai_dau(x.tu, x.den)


func _buoc_xe(dt: float) -> void:
	var vang: bool = game.su_kien == "ruot"        # lúc bị nó bò theo thì đường vắng tanh
	var vt: Vector3 = game.vi_tri
	for x: Dictionary in xe_co:
		var nhom: Node3D = x.n
		if vang:
			x.song = false
			nhom.visible = false
			continue
		if not x.song:
			_tha_xe(x, 45.0, 100.0)
			continue
		if x.goc.distance_to(vt) > 120.0:
			x.song = false
			nhom.visible = false
			continue
		x.tha = maxf(x.tha - dt, 0.0)
		var den: Vector3 = x.diem[0]
		var h: Vector3 = den - x.goc
		if h.length() < 0.4:
			x.diem.pop_front()
			if x.diem.is_empty():
				_chang_moi(x)
			continue
		h = h.normalized()
		var phai := h.cross(Vector3.UP)
		# thấy người chơi chắn trước mũi thì thắng, bóp còi, đợi lâu quá thì lách
		var muon: float = x.loai[3]
		var r: Vector3 = vt - nhom.position
		var truoc := r.dot(h)
		var ngang := (vt - (x.goc as Vector3)).dot(phai)
		var chan := truoc > 0.0 and truoc < float(x.loai[2]) + 7.0 and absf(ngang) < float(x.loai[1]) + 0.8
		if chan and game.v < muon:
			x.cho_doi += dt
			if not x.da_coi:
				x.da_coi = true
				if r.length() < 25.0:
					game.keu("coi", 1.35 if x.loai[1] < 0.5 else 0.75)
			if x.cho_doi < 1.8:
				muon = clampf((truoc - float(x.loai[2]) - 2.2) * 1.5, 0.0, muon)
			else:
				muon = 3.0
		elif truoc < -2.0 or truoc > 14.0:
			x.cho_doi = 0.0
			x.da_coi = false
		var ne_muon := 0.0
		if x.cho_doi >= 1.8 and truoc > -float(x.loai[2]) - 1.5:
			var ben := -1.0 if ngang >= 0.0 else 1.0            # lách sang phía trống
			ne_muon = ngang + ben * (float(x.loai[1]) + 1.2)
		x.ne = move_toward(x.ne, ne_muon, 2.5 * dt)
		# giữ khoảng cách với xe trước cùng chiều
		for y: Dictionary in xe_co:
			if y == x or not y.song:
				continue
			var ry: Vector3 = y.n.position - nhom.position
			var t := ry.dot(h)
			if t > 0.0 and t < 6.0 and absf(ry.dot(phai)) < 1.2 and (-y.n.global_basis.z).dot(h) > 0.3:
				muon = minf(muon, y.v * 0.9)
		x.v = move_toward(x.v, muon, (9.0 if muon < x.v else 3.0) * dt)
		x.goc += h * minf(x.v * dt, (den - (x.goc as Vector3)).length())
		nhom.position = (x.goc as Vector3) + phai * float(x.ne)
		nhom.rotation.y = lerp_angle(nhom.rotation.y, atan2(-h.x, -h.z), 1.0 - exp(-7.0 * dt))
		x.mi.position.y = sin(gio * 23.0 + nhom.get_index()) * 0.008 if x.v > 0.5 else 0.0
		# đụng xe
		if mien <= 0.0 and x.tha <= 0.0:
			var l := nhom.transform.affine_inverse() * vt
			if absf(l.x) < float(x.loai[1]) + 0.35 and absf(l.z) < float(x.loai[2]) + 0.55:
				x.tha = 4.0
				x.cho_doi = 1.8
				_dung_phai([tr("Chạy kiểu gì vậy cha nội!"), tr("Ê! Nhìn đường chớ!"), tr("Trời đất, muốn chết hả?")][rng.randi() % 3])


func _dung_phai(chu: String) -> void:
	mien = 2.0
	game.v = minf(game.v, 1.5)
	game.rung = 0.5
	game.va_cham += 1
	game.keu("dung")
	game.chuyen.emit("va_cham")
	game.loi(chu, 2.5)


# ---------------------------------------------------------------- chó

func _am_sua() -> AudioStreamWAV:
	var hz := 22050
	var d := PackedByteArray()
	var n := int(0.5 * hz)
	d.resize(n * 2)
	var pha := 0.0
	var r := RandomNumberGenerator.new()
	r.seed = 9
	for i in n:
		var t := float(i) / hz
		var u := fmod(t, 0.26) / 0.17                    # hai tiếng "gâu"
		var k := sin(PI * u) if u < 1.0 else 0.0
		pha += TAU * lerpf(520.0, 260.0, clampf(u, 0.0, 1.0)) / hz
		var s := clampf(sin(pha) * 2.5, -1.0, 1.0) * 0.55 + r.randf_range(-0.4, 0.4)
		d.encode_s16(i * 2, int(s * k * 16000))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = hz
	w.data = d
	return w


func _sua(o: Vector3) -> void:
	loa_sua.volume_db = -o.distance_to(game.vi_tri) * 0.8
	loa_sua.pitch_scale = rng.randf_range(0.85, 1.15)
	loa_sua.play()


func _dung_cho() -> void:
	# [nút đầu, nút cuối, mét từ đầu, bên lề]
	for c in [[Vector2i(1, 0), Vector2i(1, 1), 42.0, -1.0], [Vector2i(1, 0), Vector2i(2, 0), 66.0, 1.0],
			[Vector2i(0, 0), Vector2i(0, 1), 58.0, 1.0], [Vector2i(1, 2), Vector2i(2, 2), 48.0, -1.0]]:
		var a: Vector3 = game._nut(c[0].x, c[0].y)
		var b: Vector3 = game._nut(c[1].x, c[1].y)
		var h := (b - a).normalized()
		var o: Vector3 = a + h * float(c[2]) + Vector3(-h.z, 0, h.x) * float(c[3]) * 3.2
		var nhom := _nhom(o, rng.randf() * TAU)
		_mon("cho_than", nhom, Vector3.ZERO, 50.0)
		var chan: Array = []
		for x: float in [-0.11, 0.11]:
			for z: float in [-0.25, 0.25]:
				chan.append(_mon("cho_chan", nhom, Vector3(x, 0.44, z), 40.0))
		cho.append({"n": nhom, "nha": o, "kieu": "nam", "t": 0.0, "nghi": 0.0, "chan": chan, "sua": 0.0})


func _buoc_cho(dt: float) -> void:
	var vt: Vector3 = game.vi_tri
	var truoc: Vector3 = -game.xe.global_basis.z
	for c: Dictionary in cho:
		var nhom: Node3D = c.n
		var r := vt - nhom.position
		var cach := r.length()
		c.t += dt
		c.nghi = maxf(c.nghi - dt, 0.0)
		var di := Vector3.ZERO
		var toc := 0.0
		match c.kieu:
			"nam":
				if c.nghi <= 0.0 and game.su_kien == "" and cach < 9.0 and absf(game.v) > 2.0 and (-r).dot(truoc) < -1.5:   # chờ xe qua rồi mới rượt
					c.kieu = "duoi"
					c.t = 0.0
					c.sua = 0.0
					game.loi(tr("GÂU GÂU! Chó rượt. Rồ ga lên hoặc bóp còi (Space)!"), 2.5)
				elif cach < 14.0:
					nhom.rotation.y = lerp_angle(nhom.rotation.y, atan2(-r.x, -r.z), 3.0 * dt)
			"duoi":
				c.sua -= dt
				if c.sua <= 0.0:
					c.sua = rng.randf_range(0.55, 0.85)
					_sua(nhom.position)
				var dung_lai: bool = absf(game.v) < 1.0         # dừng hẳn thì nó chỉ đứng sủa
				if c.t > 0.5 and cach > (2.2 if dung_lai else 0.3):      # sủa nửa giây rồi mới phóng theo
					di = r / maxf(cach, 0.01)
					toc = 8.8
				nhom.rotation.y = atan2(-r.x, -r.z)
				if cach < 1.1 and not dung_lai and mien <= 0.0:
					_dung_phai(tr("Nó đớp trúng ống quần!"))
					_ve(c)
				elif c.t > 4.0 or cach > 16.0 or game.su_kien != "":
					_ve(c)
			"ve":
				var v: Vector3 = (c.nha as Vector3) - nhom.position
				if v.length() < 0.3:
					c.kieu = "nam"
				else:
					di = v.normalized()
					toc = 3.0
					nhom.rotation.y = atan2(-di.x, -di.z)
		if toc > 0.0:
			var moi: Vector3 = nhom.position + di * toc * dt
			if c.kieu == "ve" or game.khu_tai(moi) != "":
				nhom.position = moi
		for k in 4:
			var chan: Node3D = c.chan[k]
			chan.rotation.x = sin(gio * (17.0 if toc > 5.0 else 9.0) + (0.0 if k == 0 or k == 3 else PI)) * 0.7 if toc > 0.0 else 0.0


func _ve(c: Dictionary) -> void:
	c.kieu = "ve"
	c.nghi = 25.0


func _nghe(ten: String) -> void:
	if ten != "coi":
		return
	for c: Dictionary in cho:
		if c.kieu == "duoi" and c.n.position.distance_to(game.vi_tri) < 14.0:
			_ve(c)
			game.loi(tr("Ẳng! Nó cụp đuôi chạy về."), 1.5)


# ---------------------------------------------------------------- mưa

## Một lưới duy nhất chứa mọi giọt; shader tự cho rơi và quấn quanh camera (một lệnh vẽ).
func _dung_mua() -> void:
	var dinh := PackedVector3Array()
	var uv := PackedVector2Array()
	var r := RandomNumberGenerator.new()
	r.seed = 4
	for i in 650:
		var o := Vector3(r.randf() * 22.0, r.randf() * 11.0, r.randf() * 22.0)
		for g in [Vector2(-1, 0), Vector2(1, 0), Vector2(1, 1), Vector2(-1, 0), Vector2(1, 1), Vector2(-1, 1)]:
			dinh.append(o)
			uv.append(g)
	var mang := []
	mang.resize(Mesh.ARRAY_MAX)
	mang[Mesh.ARRAY_VERTEX] = dinh
	mang[Mesh.ARRAY_TEX_UV] = uv
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mang)
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, skip_vertex_transform, fog_disabled, shadows_disabled;
uniform vec3 tam;
varying float mo;
void vertex() {
	vec3 hop = vec3(22.0, 11.0, 22.0);
	vec3 p = VERTEX - vec3(0.0, TIME * 15.0, 0.0);
	p = tam + mod(p - tam + hop * 0.5, hop) - hop * 0.5;
	vec3 toi = CAMERA_POSITION_WORLD - p;
	float cach = length(toi);
	mo = smoothstep(1.2, 3.0, cach) * (1.0 - smoothstep(7.0, 12.0, cach));
	p += normalize(cross(vec3(0.0, 1.0, 0.0), toi)) * UV.x * 0.004 + vec3(0.03, 1.0, 0.0) * UV.y * 0.32;
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
}
void fragment() {
	ALBEDO = vec3(0.62, 0.72, 0.85);
	ALPHA = mo * 0.34;
}
"""
	mua = ShaderMaterial.new()
	mua.shader = sh
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.material_override = mua
	mi.custom_aabb = AABB(Vector3(-500, -50, -500), Vector3(1000, 100, 1000))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _process(dt: float) -> void:
	var cam: Camera3D = game.cam
	mua.set_shader_parameter("tam", cam.global_position - cam.global_basis.z * 5.0)
	if game.trang_thai != "chay":
		return
	gio += dt
	dt = minf(dt, 0.1)
	mien = maxf(mien - dt, 0.0)
	_buoc_xe(dt)
	_buoc_cho(dt)
	_buoc_nguoi(dt)
