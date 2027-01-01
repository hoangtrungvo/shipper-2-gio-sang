extends Node3D
## Trau chuốt: kim đồng hồ, phản chiếu, đường ướt, mặt tiền nổi khối, quầng đèn, vệt loang, dây điện, rác, nắp cống.

const TEX := "res://tex_game/that/"
const DONG_HO := Vector3(0, 1.0841, -0.5179)
const MAT_N := Vector3(0, 0.91, 0.41)          # pháp tuyến mặt đồng hồ
const MAT_LEN := Vector3(0, 0.41, -0.91)

var game: Node3D
var kim: Node3D
var le_khung := false
var troi_mt: Environment          # để chớp trời
var nen_goc := Color.BLACK
var chop_cho := 12.0
var chop_t := 9.0
var den_bat: OmniLight3D          # đèn duong.gd gắn lên máy quay khi bị bắt
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	rng.seed = 27
	_phan_chieu()
	_chat_lieu()
	_kim_dong_ho()
	_guong_tron()
	_den_tay()
	_quang_den()
	_day_va_rac()
	_tan_lua()


# chớp trời, đèn lửa bập bùng, neon rè, mặt nó được rọi từ dưới lên
func _anh_sang(dt: float) -> void:
	chop_cho -= dt
	if chop_cho <= 0.0 and game.trang_thai == "chay":
		chop_cho = randf_range(22.0, 45.0)
		chop_t = 0.0
		get_tree().create_timer(randf_range(0.6, 1.8)).timeout.connect(func() -> void:
			preload("res://them/giao_dien.gd").tieng(self, "sam", 0.7, randf_range(0.8, 1.05)))
	chop_t += dt
	if troi_mt:
		var loe := 1.0 if chop_t < 0.1 else (0.65 if chop_t > 0.2 and chop_t < 0.34 else 0.0)
		troi_mt.ambient_light_energy = 0.5 + loe * 1.5
		troi_mt.background_color = nen_goc.lerp(Color(0.25, 0.31, 0.46), loe)
	var t: float = game.gio
	for k in game.den.size():
		var c: Array = game.cot[k]
		var mau: Color = c[1]
		var l: OmniLight3D = game.den[k]
		if mau.r > 0.95 and mau.g < 0.5 and mau.b < 0.25:          # lửa vàng mã, đèn lồng
			l.light_energy = c[2] * (0.72 + 0.16 * sin(t * 13.0 + k) * sin(t * 7.3 + k * 2.0) + randf() * 0.24)
		elif mau.r > 0.9 and mau.g < 0.35 and mau.b > 0.35:        # neon hồng thỉnh thoảng rè
			l.light_energy = c[2] * (0.25 if fmod(t + k * 1.7, 5.0) < 0.25 and randf() < 0.5 else 1.0)
	# duong.gd để đèn trắng ngay ống kính làm mặt nó cháy sáng: hạ xuống, đổi sang ánh xác chết
	if den_bat == null and game.trang_thai == "bat" and game.cam.get_child_count() > 0:
		den_bat = game.cam.get_child(0) as OmniLight3D
		if den_bat:
			den_bat.position = Vector3(0.12, -0.42, -0.08)
			den_bat.light_color = Color(0.62, 0.9, 0.72)
	if den_bat:
		den_bat.light_energy = 0.55 if randf() > 0.12 else 0.12


# tàn vàng mã bay lên từ các đống lửa
func _tan_lua() -> void:
	var gd := preload("res://them/giao_dien.gd")
	for c: Array in game.cot:
		var o: Vector3 = c[0]
		var mau: Color = c[1]
		if o.y > 1.0 or mau.g > 0.5:
			continue
		var ds := PackedVector3Array()
		for i in 14:
			ds.append(Vector3(rng.randf_range(-0.2, 0.2), rng.randf_range(0.0, 0.2), rng.randf_range(-0.2, 0.2)))
		var p: MultiMeshInstance3D = gd.hat(ds, Color(1.0, 0.55, 0.12), 0.035, 1.4, 0.12, 2.2)
		p.position = Vector3(o.x, 0.2, o.z)
		p.visibility_range_end = 45.0
		add_child(p)


func _phan_chieu() -> void:
	var troi := PanoramaSkyMaterial.new()
	troi.panorama = load(TEX + "troi.png")
	var s := Sky.new()
	s.sky_material = troi
	s.radiance_size = Sky.RADIANCE_SIZE_128
	for c in game.get_children():
		if c is WorldEnvironment:
			c.environment.sky = s
			c.environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
			c.environment.adjustment_enabled = true
			c.environment.adjustment_contrast = 1.08
			c.environment.adjustment_saturation = 1.06
			troi_mt = c.environment
			nen_goc = troi_mt.background_color
			var g := Gradient.new()                       # bóng tối ngả lam, chỗ sáng ngả ấm
			g.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
			g.colors = PackedColorArray([Color(0.0, 0.004, 0.012), Color(0.5, 0.496, 0.5), Color(1.0, 0.975, 0.93)])
			var t := GradientTexture1D.new()
			t.gradient = g
			troi_mt.adjustment_color_correction = t


func _chat_lieu() -> void:
	var xong := {}
	for c in game.get_children():
		if not c is MeshInstance3D:
			continue
		var vl := c.material_override as StandardMaterial3D
		if vl and not xong.has(vl) and vl.albedo_texture and vl.albedo_texture.resource_path.ends_with("duong.jpg"):
			xong[vl] = true
			var le := vl.albedo_color.r > 1.2           # vỉa hè khô hơn lòng đường
			vl.albedo_texture = load(TEX + "duong.jpg")
			vl.normal_enabled = true
			vl.normal_texture = load(TEX + "duong_n.png")
			vl.normal_scale = 0.9
			if not le:
				vl.roughness = 1.0
				vl.roughness_texture = load(TEX + "duong_r.png")
				vl.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
				vl.metallic_specular = 0.75
		elif c.mesh:
			for i in c.mesh.get_surface_count():
				var m := c.mesh.surface_get_material(i) as StandardMaterial3D
				if m and not xong.has(m) and m.resource_name.length() == 4 and m.resource_name.begins_with("nha"):
					xong[m] = true
					m.normal_enabled = true
					m.normal_texture = load(TEX + m.resource_name + "_n.png")
					m.normal_scale = 1.1


# tấm gương của duong.gd là hình chữ nhật: đổi thành bầu dục cho vừa vỏ gương
func _guong_tron() -> void:
	var diem := PackedVector3Array()
	var uv := PackedVector2Array()
	var phap := PackedVector3Array()
	for i in 32:
		for g: float in [-1.0, float(i + 1), float(i)]:      # tâm, rồi hai điểm vành (chiều kim đồng hồ)
			var v := Vector2.ZERO if g < 0 else Vector2(cos(g / 32.0 * TAU), sin(g / 32.0 * TAU))
			diem.append(Vector3(v.x * 0.083, v.y * 0.048, 0))
			uv.append(Vector2(0.5 + v.x * 0.5, 0.5 - v.y * 0.5))
			phap.append(Vector3.BACK)
	var mang := []
	mang.resize(Mesh.ARRAY_MAX)
	mang[Mesh.ARRAY_VERTEX] = diem
	mang[Mesh.ARRAY_TEX_UV] = uv
	mang[Mesh.ARRAY_NORMAL] = phap
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mang)
	for c in game.xe.get_children():
		if c is MeshInstance3D and c.mesh is QuadMesh:
			c.mesh = am


func _den_tay() -> void:
	for ben: float in [-1.0, 1.0]:
		var l := OmniLight3D.new()
		l.position = Vector3(ben * 0.42, 1.34, -0.3)
		l.light_color = Color(1.0, 0.72, 0.45) if ben < 0 else Color(0.55, 0.7, 1.0)
		l.light_energy = 0.3
		l.omni_range = 0.75
		game.xe.add_child(l)


func _kim_dong_ho() -> void:
	kim = Node3D.new()
	game.xe.add_child(kim)
	kim.position = DONG_HO
	var do := StandardMaterial3D.new()
	do.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	do.albedo_color = Color(0.85, 0.12, 0.06)
	var b := BoxMesh.new()
	b.size = Vector3(0.068, 0.0042, 0.002)
	var mi := MeshInstance3D.new()
	mi.mesh = b
	mi.material_override = do
	mi.position = Vector3(0.022, 0, 0)
	kim.add_child(mi)
	var chot := CylinderMesh.new()
	chot.top_radius = 0.008
	chot.bottom_radius = 0.009
	chot.height = 0.007
	var den := StandardMaterial3D.new()
	den.albedo_color = Color(0.06, 0.06, 0.07)
	den.roughness = 0.25
	var c := MeshInstance3D.new()
	c.mesh = chot
	c.material_override = den
	c.rotation.x = PI / 2
	kim.add_child(c)
	_xoay_kim(0.0)


func _xoay_kim(kmh: float) -> void:
	var g := deg_to_rad(210.0 - kmh * 3.0)
	var h := Vector3.RIGHT * cos(g) + MAT_LEN * sin(g)
	kim.basis = Basis(h, MAT_N.cross(h), MAT_N).orthonormalized()


func _process(dt: float) -> void:
	_anh_sang(dt)
	le_khung = not le_khung          # gương vẽ cách khung cho nhẹ máy
	if le_khung:
		game.guong_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_xoay_kim(absf(game.v) * 3.6 + sin(Time.get_ticks_msec() * 0.021) * minf(absf(game.v), 1.0) * 0.8)


func _sang(anh: String, quay_mat := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	m.albedo_texture = load(TEX + anh)
	m.vertex_color_use_as_albedo = true
	m.disable_fog = true
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	m.distance_fade_min_distance = 75.0          # xa hơn thì tắt dần
	m.distance_fade_max_distance = 25.0
	if quay_mat:
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		m.billboard_keep_scale = true
	return m


func _nhieu(mesh: Mesh, vl: Material, ds: Array, xa := 0.0) -> void:
	if ds.is_empty():
		return
	var giua := Vector3.ZERO
	for d in ds:
		giua += d[0].origin
	giua /= ds.size()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = ds.size()
	for i in ds.size():
		var t: Transform3D = ds[i][0]
		t.origin -= giua
		mm.set_instance_transform(i, t)
		mm.set_instance_color(i, ds[i][1])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = vl
	mi.position = giua
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if xa > 0.0:
		mi.visibility_range_end = xa
	add_child(mi)


func _quang_den() -> void:
	var quang: Array = []
	var vet: Array = []
	for c: Array in game.cot:
		var o: Vector3 = c[0]
		var mau: Color = c[1]
		var co := 2.0 if o.y > 4.0 else (1.1 if o.y > 2.0 else 0.8)
		quang.append([Transform3D(Basis.from_scale(Vector3.ONE * co), o), Color(mau, 0.55)])
		var doc := true                           # đường chạy theo trục z
		for d in game.duong_di:
			if d[1] != "nga" and d[0].grow(3.0).has_point(Vector2(o.x, o.z)):
				doc = d[0].size.y > d[0].size.x
				break
		var b := Basis(Vector3.UP, 0.0 if doc else PI / 2) * Basis.from_scale(Vector3(1.5, 1.0, 7.5))
		if game.khu_tai(Vector3(o.x, 0, o.z)) != "":
			vet.append([Transform3D(b, Vector3(o.x, 0.02, o.z)), Color(mau, 0.3)])
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	_nhieu(q, _sang("quang.png", true), quang)
	var p := PlaneMesh.new()
	p.size = Vector2.ONE
	_nhieu(p, _sang("vet.png"), vet)


func _phang(mau: Color, nham: float, kim_loai := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = mau
	m.roughness = nham
	m.metallic = kim_loai
	m.vertex_color_use_as_albedo = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _day(ds: PackedVector3Array, a: Vector3, b: Vector3, vong: float) -> void:
	var truoc := a
	for i in range(1, 9):
		var k := i / 8.0
		var o := a.lerp(b, k) + Vector3(0, -vong * 4.0 * k * (1.0 - k), 0)
		ds.append(truoc)
		ds.append(o)
		truoc = o


func _day_va_rac() -> void:
	var den := StandardMaterial3D.new()
	den.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	den.albedo_color = Color(0.07, 0.075, 0.09)
	var giay := QuadMesh.new()
	giay.size = Vector2.ONE
	var vl_rac := _phang(Color.WHITE, 0.75)
	var cong := PlaneMesh.new()
	cong.size = Vector2(0.72, 0.72)
	var vl_cong := _phang(Color.WHITE, 0.4, 0.5)
	vl_cong.albedo_texture = load(TEX + "nap.png")
	vl_cong.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	for d: Array in game.DOAN:
		var a: Vector3 = game._nut(d[0], d[1])
		var b: Vector3 = game._nut(d[2], d[3])
		var khu: String = d[4]
		var w: float = game.RONG[khu]
		var h := (b - a).normalized()
		var p := Vector3(-h.z, 0, h.x)
		var giua := (a + b) / 2.0
		if khu != "cau":
			var ds := PackedVector3Array()
			var s := 10.0
			while s < game.NUT - 10.0:
				var o := a + h * s - giua
				for i in rng.randi_range(2, 5):              # búi dây vắt ngang
					_day(ds, o - p * (w / 2 + 0.6) + Vector3(0, rng.randf_range(5.0, 6.6), 0),
						o + p * (w / 2 + 0.6) + h * rng.randf_range(-3, 3) + Vector3(0, rng.randf_range(4.8, 6.6), 0), rng.randf_range(0.15, 0.6))
				for ben: float in [-1.0, 1.0]:               # chùm dây chạy dọc
					for i in 4:
						var cao := 5.3 + i * 0.22
						_day(ds, o + p * ben * (w / 2 + 0.35) + Vector3(0, cao + rng.randf_range(-0.2, 0.2), 0),
							o + h * 9.0 + p * ben * (w / 2 + 0.35) + Vector3(0, cao + rng.randf_range(-0.2, 0.2), 0), rng.randf_range(0.1, 0.45))
				s += 9.0
			var mang := []
			mang.resize(Mesh.ARRAY_MAX)
			mang[Mesh.ARRAY_VERTEX] = ds
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, mang)
			var mi := MeshInstance3D.new()
			mi.mesh = am
			mi.material_override = den
			mi.position = giua
			mi.visibility_range_end = 100.0
			add_child(mi)
		# rác dồn mép đường, chia hai khúc để xa thì ẩn
		for khuc in 2:
			var rac: Array = []
			var nap: Array = []
			for i in (90 if khu == "hem" or khu == "cho" else 55):
				var s := 6.0 + khuc * 54.0 + rng.randf() * 54.0
				var lech := (w / 2 - absf(rng.randfn(0.0, 0.5))) * (1.0 if rng.randf() < 0.5 else -1.0)
				var co := Vector2(rng.randf_range(0.05, 0.17), rng.randf_range(0.04, 0.11))
				var bs := Basis(Vector3.UP, rng.randf() * TAU) * Basis(Vector3.RIGHT, -PI / 2) * Basis.from_scale(Vector3(co.x, co.y, 1))
				var mau: Color = [Color(0.5, 0.48, 0.4), Color(0.2, 0.13, 0.05), Color(0.08, 0.14, 0.05), Color(0.35, 0.06, 0.05), Color(0.55, 0.42, 0.12)][rng.randi() % 5]
				rac.append([Transform3D(bs, a + h * s + p * lech + Vector3(0, 0.012 + rng.randf() * 0.004, 0)), mau])
			for i in 2:
				var o := a + h * (14.0 + khuc * 54.0 + i * 26.0) + p * rng.randf_range(-w / 3, w / 3)
				nap.append([Transform3D(Basis(Vector3.UP, rng.randf() * TAU), o + Vector3(0, 0.006, 0)), Color.WHITE])
			_nhieu(giay, vl_rac, rac, 55.0)
			_nhieu(cong, vl_cong, nap, 60.0)
