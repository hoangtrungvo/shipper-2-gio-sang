extends Node3D
## Bóng đổ giả (nhẹ máy): bóng bạn ngồi xe theo hai đèn gần nhất, bóng chân người, xe, đồ vật.
## Không đụng tới khách ở chợ đơn 1: người giả phải không có bóng.

const TEX := "res://tex_game/that/"
const DONG := ["nguoi", "di_", "cho_than", "xe_", "nguoi_"]      # món của phố đông cần bóng

var game: Node3D
var doi: Array = []              # [MeshInstance3D, StandardMaterial3D]
var tron: StandardMaterial3D


func _vl(anh: String, dam: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = load(TEX + anh)
	m.albedo_color = Color(1, 1, 1, dam)
	m.render_priority = 1                # vẽ đè lên vệt đèn loang
	return m


func _tam() -> PlaneMesh:
	var p := PlaneMesh.new()
	p.size = Vector2.ONE
	return p


func _ready() -> void:
	var p := _tam()
	tron = _vl("bong_tron.png", 0.75)
	for i in 2:
		var mi := MeshInstance3D.new()
		mi.mesh = p
		mi.material_override = _vl("bong_nguoi.png", 0.0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		doi.append([mi, mi.material_override])
	var duoi := MeshInstance3D.new()         # bóng tiếp đất ngay dưới xe
	duoi.mesh = p
	duoi.material_override = tron
	duoi.scale = Vector3(1.1, 1, 2.1)
	duoi.position.y = 0.022
	game.xe.add_child(duoi)
	_dung_yen(p)
	for n in game.phan:
		if n.get_script().resource_path.ends_with("pho_dong.gd"):
			_cho_pho_dong(n, p)


func _bong_cho(mi: MeshInstance3D) -> Transform3D:
	var h := mi.mesh.get_aabb()
	var co := Vector3(maxf(h.size.x * 1.25, 0.55), 1, maxf(h.size.z * 1.25, 0.55))
	var giua := h.get_center()
	return Transform3D(Basis.from_scale(co), Vector3(giua.x, 0.018, giua.z))


# người và xe của phố đông: bóng đi theo từng món
func _cho_pho_dong(goc: Node, p: PlaneMesh) -> void:
	for mi: MeshInstance3D in goc.find_children("*", "MeshInstance3D", true, false):
		var ten := String(mi.name)
		if mi.mesh is PrimitiveMesh or not DONG.any(func(d: String) -> bool: return ten.begins_with(d)):
			continue
		var b := MeshInstance3D.new()
		b.mesh = p
		b.material_override = tron
		b.transform = _bong_cho(mi)
		b.visibility_range_end = 45.0
		mi.add_child(b)


# xe dựng lề, thùng rác, sạp chợ: đứng yên nên gom một lệnh vẽ cho mỗi khu vực
func _dung_yen(p: PlaneMesh) -> void:
	var mon := []
	for ten in ["xe_do", "xe_xanh", "thung_rac", "sap"]:
		mon.append(game.kho[ten].mesh)
	var o := {}
	for c in game.get_children():
		if c is MeshInstance3D and c.mesh in mon:
			var k := Vector2i(roundi(c.position.x / 40.0), roundi(c.position.z / 40.0))
			if not o.has(k):
				o[k] = []
			o[k].append(c.transform * _bong_cho(c))
	for k: Vector2i in o:
		var giua := Vector3(k.x * 40.0, 0, k.y * 40.0)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = p
		mm.instance_count = o[k].size()
		for i in o[k].size():
			var t: Transform3D = o[k][i]
			t.origin -= giua
			mm.set_instance_transform(i, t)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = tron
		mi.position = giua
		mi.visibility_range_end = 80.0
		add_child(mi)


func _process(_dt: float) -> void:
	# hai đèn rọi mạnh nhất vào xe lúc này
	var vt: Vector3 = game.vi_tri
	var chon := [[0.0, Vector3.ZERO, 0.0], [0.0, Vector3.ZERO, 0.0]]
	for c: Array in game.cot:
		var d := Vector3(vt.x - c[0].x, 0, vt.z - c[0].z)
		var r := d.length()
		var manh: float = clampf(1.0 - r / 17.0, 0.0, 1.0) * minf(c[2] / 2.0, 1.0)
		if manh > chon[0][0]:
			chon[1] = chon[0]
			chon[0] = [manh, d, r]
		elif manh > chon[1][0]:
			chon[1] = [manh, d, r]
	for i in 2:
		var mi: MeshInstance3D = doi[i][0]
		var manh: float = chon[i][0]
		var r: float = chon[i][2]
		mi.visible = manh > 0.02 and r > 0.3 and game.trang_thai == "chay"
		if not mi.visible:
			continue
		var h: Vector3 = chon[i][1] / r
		var dai := clampf(2.6 + r * 0.55, 2.6, 8.0)
		mi.basis = Basis.looking_at(h) * Basis.from_scale(Vector3(1.5, 1, dai))
		mi.position = vt + h * (dai * 0.5 - 0.6) + Vector3(0, 0.026 + i * 0.002, 0)
		doi[i][1].albedo_color.a = minf(manh * 1.0, 0.5) * smoothstep(0.3, 2.0, r)
