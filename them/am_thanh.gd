extends Node
## Âm thanh của game (tệp trong res://am/, sinh bằng cong_cu/tao_am.py).
## duong.gd gắn nút này vào cảnh phố; main.gd chỉ mượn các hàm static bên dưới.

var game

# ---------- dùng chung ----------
static func nap(ten: String) -> AudioStreamWAV:
	return load("res://am/%s.wav" % ten)


static func lap(ten: String) -> AudioStreamWAV:
	var w := nap(ten)
	w.loop_begin = 0
	w.loop_end = int(w.get_length() * w.mix_rate)
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	return w


## mỗi lần kêu chọn một biến thể: ten_0 .. ten_(so-1)
static func tron(ten: String, so: int) -> AudioStreamRandomizer:
	var r := AudioStreamRandomizer.new()
	for i in so:
		r.add_stream(-1, nap("%s_%d" % [ten, i]))
	return r


## trình phát lặp, chạy sẵn ở âm lượng 0
static func vong(cha: Node, ten: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.stream = lap(ten)
	p.volume_linear = 0.0
	cha.add_child(p)
	p.play(randf() * p.stream.get_length())
	return p


## kéo âm lượng về `to` (0..1), `toc` = đơn vị mỗi giây
static func chinh(p: AudioStreamPlayer, to: float, dt: float, toc := 0.8) -> void:
	p.volume_linear = move_toward(p.volume_linear, to, toc * dt)


static func chan_vo() -> void:
	for i in AudioServer.get_bus_effect_count(0):
		if AudioServer.get_bus_effect(0, i) is AudioEffectHardLimiter:
			return
	var l := AudioEffectHardLimiter.new()
	l.ceiling_db = -0.5
	AudioServer.add_bus_effect(0, l)


# ---------- phố đêm ----------
const KHU := ["hem", "neon", "cho", "cau", "mo"]

var nhac := {}                  # khu -> trình phát
var khu_cu := "cho"
var may2: AudioStreamPlayer     # vòng tua cao
var gio_xe: AudioStreamPlayer
var dem: AudioStreamPlayer
var ech: AudioStreamPlayer
var mua: AudioStreamPlayer
var tim: AudioStreamPlayer
var duoi: AudioStreamPlayer
var tham: AudioStreamPlayer
var tua := 0.0                  # vòng tua 0..1
var v_cu := 0.0
var cho_cho := 8.0
var cho_cu := 14.0
var cho_thang := 0.0
var cho_mua: Node               # phần nào cho biết trời mưa
var pho: Node                   # phần "phố đông" (nếu có): xe khác, chó
var ngang: AudioStreamPlayer    # tiếng máy chiếc xe gần nhất
var cach_cu := 99.0


func _ready() -> void:
	if game == null:
		return
	chan_vo()
	var t: Dictionary = game.tieng
	t["dung"] = nap("va")
	t["coi"] = nap("coi")
	t["ting"] = nap("ting")
	t["ru"] = nap("ru")
	t["lach"] = tron("cao", 4)
	for ten in ["xong", "thua", "het", "thang_rit", "cho_sua", "cu", "coc"]:
		t[ten] = nap(ten)
	game.may_no.stream = lap("may_cham")
	game.may_no.volume_linear = 0.6
	game.may_no.play()
	may2 = vong(self, "may_nhanh")
	gio_xe = vong(self, "gio_xe")
	dem = vong(self, "dem")
	ech = vong(self, "ech")
	mua = vong(self, "mua")
	tim = vong(self, "tim")
	duoi = vong(self, "duoi")
	tham = vong(self, "thi_tham")
	for k: String in KHU:
		nhac[k] = vong(self, "khu_" + k)
	game.chuyen.connect(_chuyen)
	ngang = vong(self, "xe_ngang")
	for n in game.phan:
		if "xe_co" in n:
			pho = n
	if pho and pho.get("loa_sua") is AudioStreamPlayer:
		pho.get("loa_sua").stream = nap("cho_gan")


func _chuyen(ten: String) -> void:
	match ten:
		"giao_xong": game.keu("xong")
		"bat_dau_bat": game.keu("het")
		"thua": game.keu("thua")


# mức mưa 0..1: đọc biến "mua"/"muc_mua"/"dang_mua" của phần khác (bool hoặc số)
func _muc_mua() -> float:
	if not is_instance_valid(cho_mua):
		for n in game.phan:
			if n != self and ("muc_mua" in n or "dang_mua" in n or "mua" in n):
				cho_mua = n
				break
	if not is_instance_valid(cho_mua):
		return 0.0
	for ten in ["muc_mua", "dang_mua", "mua"]:
		var x: Variant = cho_mua.get(ten)
		if x is bool:
			return 1.0 if x else 0.0
		if x is float or x is int:
			return clampf(x, 0.0, 1.0)
	return 1.0 if cho_mua.get("mua") != null else 0.0


func _xe(dt: float) -> void:
	var v: float = absf(game.v)
	var tang_toc := (v - v_cu) / maxf(dt, 0.001)
	v_cu = v
	var no: AudioStreamPlayer = game.may_no
	if not no.playing:                  # bị bắt / tới nơi: duong.gd tắt máy
		chinh(may2, 0.0, dt, 4.0)
		chinh(gio_xe, 0.0, dt, 2.0)
		return
	# ba số: tua leo lên rồi tụt khi sang số
	var dich := 0.0
	if v > 0.15:
		if v < 3.6:
			dich = v / 3.6 * 0.75
		elif v < 7.2:
			dich = lerpf(0.35, 0.85, (v - 3.6) / 3.6)
		else:
			dich = lerpf(0.55, 1.0, (v - 7.2) / 3.8)
	tua = lerpf(tua, dich, 1.0 - exp(-8.0 * dt))
	var ga := 1.0 if tang_toc > 0.5 else (0.6 if tang_toc < -0.5 else 0.8)
	var cao := smoothstep(0.15, 0.6, tua)
	no.pitch_scale = 0.9 + tua * 1.3
	may2.pitch_scale = 0.55 + tua * 0.75
	chinh(no, (1.0 - cao * 0.85) * 0.6 * lerpf(ga, 1.0, 0.4), dt, 2.5)
	chinh(may2, cao * 0.55 * ga, dt, 2.5)
	gio_xe.pitch_scale = 0.8 + v * 0.05
	chinh(gio_xe, pow(v / 11.0, 2.0) * 0.5, dt, 1.0)
	cho_thang -= dt
	if tang_toc < -7.0 and game.v > 4.5 and cho_thang <= 0.0 and game.rung <= 0.0:
		game.keu("thang_rit", randf_range(0.9, 1.1))
		cho_thang = 2.5


# xe khác: càng gần càng to, đang lại gần thì cao hơn, đi xa thì trầm xuống
func _xe_khac(dt: float, nen: float) -> void:
	var cach := 99.0
	var hoi := false
	if pho:
		for x: Dictionary in pho.get("xe_co"):
			if x.song and x.n.position.distance_to(game.vi_tri) < cach:
				cach = x.n.position.distance_to(game.vi_tri)
				hoi = x.loai[1] > 0.5           # xe hơi, ba gác: máy trầm
	var lai_gan := clampf((cach_cu - cach) / maxf(dt, 0.001) / 15.0, -1.0, 1.0) if absf(cach - cach_cu) < 4.0 else 0.0
	cach_cu = cach
	ngang.pitch_scale = lerpf(ngang.pitch_scale, (0.65 if hoi else 1.0) * (1.0 + 0.12 * lai_gan), 1.0 - exp(-6.0 * dt))
	chinh(ngang, nen * pow(clampf(1.0 - cach / 30.0, 0.0, 1.0), 2.0) * 0.7, dt, 1.5)


func _process(dt: float) -> void:
	if game == null:
		return
	var tt: String = game.trang_thai
	var chay := tt == "chay"
	_xe(dt)
	var khu: String = game.khu_tai(game.vi_tri)
	if khu in nhac:
		khu_cu = khu

	# ma: đuổi, ngồi sau, đứng bên đường
	var gan := 0.0                      # 0..1, càng cao càng sát
	var rin := 0.0                      # tiếng thì thầm
	var rot := 0.0                      # nhạc rượt
	if chay and game.su_kien == "ruot":
		gan = clampf(1.0 - (game.khoang - 1.4) / 18.0, 0.25, 1.0)
		rot = 0.3 + 0.55 * gan
	elif chay and game.su_kien == "sau":
		gan = clampf(0.35 + game.su_kien_t / 20.0, 0.0, 1.0)
		rin = 0.55 + 0.45 * gan
	elif chay and game.ma_dung.visible:
		rin = clampf(1.0 - (game.ma_dung.position.distance_to(game.vi_tri) - 9.0) / 18.0, 0.0, 1.0) * 0.5
	tim.pitch_scale = 0.9 + gan * 0.7
	chinh(tim, gan * 0.9, dt, 1.5)
	chinh(duoi, rot, dt, 0.6)
	chinh(tham, rin, dt, 0.7)

	var nen := 1.0
	if tt == "bat":
		nen = 0.0
	elif tt == "het":
		nen = 0.35
	var troi := _muc_mua()
	_xe_khac(dt, nen)
	var mo := 1.0 if khu_cu == "mo" else 0.0
	var ve := 1.0 if khu_cu in ["hem", "mo", "cau"] else 0.45     # ếch nhái chỗ vắng
	var de_xe := 1.0 - 0.35 * clampf(absf(game.v) / 11.0, 0.0, 1.0)
	chinh(dem, nen * 0.8 * de_xe * (1.0 - troi * 0.4), dt)
	chinh(ech, nen * ve * de_xe * (0.5 + troi * 0.4), dt, 0.3)
	chinh(mua, nen * troi * 0.75, dt, 0.4)
	for k: String in nhac:
		var to := nen * (0.75 if k == khu_cu else 0.0) * (1.0 - rot * 0.6)
		chinh(nhac[k], to, dt, 4.0 if tt == "bat" else 0.35)

	if not chay:
		return
	cho_cho -= dt
	if cho_cho <= 0.0:
		cho_cho = randf_range(11.0, 28.0) * (0.6 if mo > 0.0 else 1.0)
		_xa("cho_sua", randf_range(0.8, 1.15), randf_range(0.35, 0.9))
	cho_cu -= dt
	if cho_cu <= 0.0:
		cho_cu = randf_range(14.0, 30.0)
		if khu_cu in ["mo", "cau", "hem"]:
			_xa("cu", randf_range(0.9, 1.1), randf_range(0.5, 0.9))


func _xa(ten: String, cao: float, to: float) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = game.tieng[ten]
	p.pitch_scale = cao
	p.volume_linear = to
	add_child(p)
	p.finished.connect(p.queue_free)
	p.play()
