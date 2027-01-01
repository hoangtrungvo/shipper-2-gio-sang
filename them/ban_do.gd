extends Node
## Bản đồ nhỏ kiểu app giao hàng: xoay theo hướng xe, đường có bề rộng, vạch sẵn lộ trình tới chỗ giao.

const GD := preload("res://them/giao_dien.gd")
const CO := Vector2(210, 270)
const TAM := Vector2(105, 172)          # chỗ mũi tên người chơi
const TL := 1.15                        # điểm ảnh mỗi mét
const DAU := 24.0                       # thanh trên
const DUOI := 34.0                      # thanh dưới
const NHAT := {"hem": Color(0.47, 0.44, 0.38), "neon": Color(0.62, 0.30, 0.52), "cho": Color(0.66, 0.50, 0.22),
	"cau": Color(0.25, 0.46, 0.70), "mo": Color(0.30, 0.50, 0.38)}

var game: Node3D
var o: Control
var canh: Array = []                    # [đầu, cuối, khu]
var luoi := AStar2D.new()
var lo_trinh := PackedVector2Array()
var tinh := 0.0
var vo: StyleBoxFlat                    # vỏ máy bo góc
var dam: Font


func _ready() -> void:
	o = game.ban_do
	o.draw.disconnect(game._ve_ban_do)
	o.draw.connect(_ve)
	o.clip_contents = true
	dam = GD.font(true)
	vo = StyleBoxFlat.new()
	vo.draw_center = false
	vo.border_color = Color(0.03, 0.05, 0.065)
	vo.set_border_width_all(5)
	vo.set_corner_radius_all(16)
	vo.corner_detail = 5
	for d: Array in game.DOAN:
		canh.append([_p(game._nut(d[0], d[1])), _p(game._nut(d[2], d[3])), d[4]])
	canh.append([_p(game._nut(1, 2)), Vector2(0, -248), "hem"])


func _p(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


# đoạn đường gần một điểm nhất: [số đoạn, điểm chiếu lên đường]
func _gan(q: Vector2) -> Array:
	var tot := [0, q]
	var xa := INF
	for i in canh.size():
		var c := Geometry2D.get_closest_point_to_segment(q, canh[i][0], canh[i][1])
		if c.distance_to(q) < xa:
			xa = c.distance_to(q)
			tot = [i, c]
	return tot


func _tim_duong(tu: Vector2, den: Vector2) -> PackedVector2Array:
	var a := _gan(tu)
	var b := _gan(den)
	if a[0] == b[0]:
		return PackedVector2Array([a[1], b[1]])
	luoi.clear()
	var ma := {}
	var nut := func(q: Vector2) -> int:
		if not ma.has(q):
			ma[q] = ma.size()
			luoi.add_point(ma[q], q)
		return ma[q]
	for i in canh.size():
		var x: int = nut.call(canh[i][0])
		var y: int = nut.call(canh[i][1])
		if i != a[0] and i != b[0]:
			luoi.connect_points(x, y)
	var dau: Array = [a, b].map(func(g: Array) -> int:
		var n: int = nut.call(g[1])
		for q: Vector2 in [canh[g[0]][0], canh[g[0]][1]]:
			var k: int = nut.call(q)
			if k != n:
				luoi.connect_points(n, k)
		return n)
	return luoi.get_point_path(dau[0], dau[1])


func _process(dt: float) -> void:
	tinh -= dt
	if tinh <= 0.0:
		tinh = 0.25
		lo_trinh = _tim_duong(_p(game.vi_tri), _p(game.DON[game.da_giao][2]))


# gom cả nền, nhà, đường, lộ trình vào MỘT lệnh vẽ: mỗi đa giác vẽ lẻ tốn một lượt, máy yếu mất gần 3 ms
var dinh := PackedVector2Array()
var sac := PackedColorArray()
var so := PackedInt32Array()


func _tu_giac(a: Vector2, b: Vector2, c: Vector2, d: Vector2, mau: Color) -> void:
	var n := dinh.size()
	dinh.append_array(PackedVector2Array([a, b, c, d]))
	sac.append_array(PackedColorArray([mau, mau, mau, mau]))
	so.append_array(PackedInt32Array([n, n + 1, n + 2, n, n + 2, n + 3]))


func _doan(a: Vector2, b: Vector2, rong: float, mau: Color) -> void:
	var p := (b - a).orthogonal().normalized() * rong / 2.0
	_tu_giac(a + p, b + p, b - p, a - p, mau)


func _tron(tam: Vector2, r: float, mau: Color) -> void:
	var n := dinh.size()
	dinh.append(tam)
	sac.append(mau)
	for i in 8:
		dinh.append(tam + Vector2.from_angle(i * TAU / 8.0) * r)
		sac.append(mau)
	for i in 8:
		so.append_array(PackedInt32Array([n, n + 1 + i, n + 1 + (i + 1) % 8]))


func _ve() -> void:
	var vt := _p(game.vi_tri)
	var quay: float = game.quay
	var doi := func(q: Vector2) -> Vector2: return TAM + (q - vt).rotated(quay) * TL
	dinh.clear()
	sac.clear()
	so.clear()
	_tu_giac(Vector2.ZERO, Vector2(CO.x, 0), CO, Vector2(0, CO.y), Color(0.05, 0.08, 0.108, 0.95))
	# ô phố, mỗi ô có vài mái nhà chìm (chỉ những ô gần)
	for i in [-1, 0, 1, 2]:
		for j in [-1, 0, 1, 2]:
			var g := Vector2((i - 1) * 120.0 + 13, -(j + 1) * 120.0 + 13)
			if (g + Vector2(47, 47)).distance_squared_to(vt) > 42000.0:
				continue
			for m: Array in [[Rect2(0, 0, 94, 94), Color(0.082, 0.125, 0.157)],
					[Rect2(8, 9, 34, 26), Color(0.105, 0.155, 0.19)], [Rect2(52, 12, 30, 44), Color(0.1, 0.145, 0.18)],
					[Rect2(12, 50, 28, 32), Color(0.1, 0.15, 0.175)], [Rect2(50, 66, 36, 18), Color(0.108, 0.16, 0.19)]]:
				var r: Rect2 = m[0]
				_tu_giac(doi.call(g + r.position), doi.call(g + Vector2(r.end.x, r.position.y)),
					doi.call(g + r.end), doi.call(g + Vector2(r.position.x, r.end.y)), m[1])
	# đường: viền tối trước, lòng đường sau
	for lop in 2:
		for c: Array in canh:
			var w: float = game.RONG[c[2]] * TL + (5.0 if lop == 0 else 0.0)
			var mau: Color = Color(0.015, 0.022, 0.034) if lop == 0 else NHAT[c[2]]
			var a: Vector2 = doi.call(c[0])
			var b: Vector2 = doi.call(c[1])
			_doan(a, b, w, mau)
			_tron(a, w / 2.0, mau)
			_tron(b, w / 2.0, mau)
	# lộ trình: nét xanh, chấm sáng chạy dọc theo chiều đi
	if lo_trinh.size() > 1:
		var duong := PackedVector2Array([TAM])
		for q in lo_trinh:
			duong.append(doi.call(q))
		for lop: Array in [[8.0, Color(0.02, 0.18, 0.11)], [4.0, Color(0.35, 1.0, 0.65)]]:
			for i in range(1, duong.size()):
				_doan(duong[i - 1], duong[i], lop[0], lop[1])
				_tron(duong[i], lop[0] / 2.0, lop[1])
		var lech := fmod(game.gio * 26.0, 18.0)
		for i in range(1, duong.size()):
			var a := duong[i - 1]
			var b := duong[i]
			var huong := (b - a).normalized()
			var dai := minf(a.distance_to(b), 320.0)
			var s := lech
			while s < dai:
				_doan(a + huong * (s - 1.5), a + huong * (s + 1.5), 3.0, Color(0.9, 1.0, 0.95))
				s += 18.0
	RenderingServer.canvas_item_add_triangle_array(o.get_canvas_item(), so, dinh, sac)
	# ghim chỗ giao: ở ngoài khung thì dán vào mép
	var dich: Vector2 = doi.call(_p(game.DON[game.da_giao][2]))
	var ghim := dich.clamp(Vector2(16, DAU + 30), Vector2(CO.x - 16, CO.y - DUOI - 12))
	var nhip := fmod(game.gio, 1.4) / 1.4
	o.draw_arc(ghim, 7.0 + nhip * 11.0, 0, TAU, 24, Color(0.35, 1.0, 0.65, 1.0 - nhip), 2.0, true)
	o.draw_circle(ghim + Vector2(0, 2), 3.0, Color(0, 0, 0, 0.5))
	o.draw_colored_polygon(PackedVector2Array([ghim + Vector2(-6.5, -11), ghim + Vector2(6.5, -11), ghim]), Color(0.95, 0.26, 0.28))
	o.draw_circle(ghim + Vector2(0, -15), 7.8, Color(0.95, 0.26, 0.28))
	o.draw_circle(ghim + Vector2(0, -15), 3.0, Color.WHITE)
	# người chơi + chùm đèn
	o.draw_polygon(PackedVector2Array([TAM, TAM + Vector2(-34, -62), TAM + Vector2(34, -62)]),
		PackedColorArray([Color(1.0, 0.93, 0.6, 0.34), Color(1.0, 0.93, 0.6, 0.0), Color(1.0, 0.93, 0.6, 0.0)]))
	o.draw_circle(TAM, 12.0, Color(0.2, 0.55, 1.0, 0.32))
	var ten := PackedVector2Array([TAM + Vector2(0, -11), TAM + Vector2(8, 8), TAM + Vector2(0, 4), TAM + Vector2(-8, 8)])
	o.draw_colored_polygon(ten, Color.WHITE)
	# thanh trên: đèn tín hiệu nhấp nháy, trạng thái
	o.draw_rect(Rect2(0, 0, CO.x, DAU + 3), Color(0.025, 0.043, 0.058, 0.97))
	o.draw_rect(Rect2(0, DAU + 3, CO.x, 1.5), Color(0.36, 0.98, 0.66, 0.55))
	o.draw_circle(Vector2(18, 15), 3.5, Color(0.36, 0.98, 0.66, 1.0 if fmod(game.gio, 1.0) < 0.6 else 0.3))
	o.draw_string(dam, Vector2(28, 20), tr("ĐANG GIAO"), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.8, 0.92, 0.9))
	for i in 4:                                            # vạch sóng
		o.draw_rect(Rect2(CO.x - 30 + i * 4.5, 19 - (i + 1) * 2.5, 3, (i + 1) * 2.5), Color(0.8, 0.92, 0.9, 0.85 if i < 3 else 0.3))
	# la bàn
	var bac := Vector2(0, -1).rotated(quay)
	var la := Vector2(CO.x - 22, DAU + 22)
	o.draw_circle(la, 12.0, Color(0.02, 0.03, 0.045, 0.9))
	o.draw_arc(la, 12.0, 0, TAU, 24, Color(0.6, 0.75, 0.8, 0.5), 1.0, true)
	o.draw_line(la, la + bac * 9.0, Color(1.0, 0.35, 0.3), 2.5, true)
	o.draw_line(la, la - bac * 9.0, Color(0.7, 0.75, 0.8), 2.5, true)
	# thanh dưới: tên khu + quãng đường
	var met := 0.0
	for i in range(1, lo_trinh.size()):
		met += lo_trinh[i - 1].distance_to(lo_trinh[i])
	var khu: String = game.khu_tai(game.vi_tri)
	o.draw_rect(Rect2(0, CO.y - DUOI, CO.x, DUOI), Color(0.025, 0.043, 0.058, 0.98))
	o.draw_rect(Rect2(0, CO.y - DUOI - 2, CO.x, 2), NHAT.get(khu, Color(0.6, 0.75, 0.8)))
	o.draw_string(dam, Vector2(13, CO.y - 13), tr(game.TEN_KHU.get(khu, tr("Ngã tư"))),
		HORIZONTAL_ALIGNMENT_LEFT, 128, 12, Color(0.9, 0.96, 0.93))
	o.draw_string(dam, Vector2(0, CO.y - 12), "%d m" % int(met), HORIZONTAL_ALIGNMENT_RIGHT, CO.x - 13, 16, Color(0.35, 1.0, 0.65))
	o.draw_style_box(vo, Rect2(Vector2.ZERO, CO))
	o.draw_rect(Rect2(Vector2(5, 5), CO - Vector2(10, 10)), Color(0.5, 0.7, 0.75, 0.16), false, 1.0)
