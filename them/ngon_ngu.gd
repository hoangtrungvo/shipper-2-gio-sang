extends RefCounted
## Bảng dịch: chữ tiếng Việt trong code là khóa, tiếng Anh là bản dịch.

const EN := {
	# phố
	"Hẻm cũ": "Old Alley", "Đại lộ neon": "Neon Boulevard", "Chợ đêm": "Night Market", "Cầu sắt": "Iron Bridge",
	"Đường nghĩa địa": "Cemetery Road", "Ngã tư": "Crossroads",
	"Trà sữa ít đường": "Milk tea, less sugar", "Sạp số 7, CHỢ ĐÊM": "Stall 7, NIGHT MARKET",
	"Gói kỹ giùm, đừng để nó nguội.": "Wrap it well, don't let it go cold.",
	"Hủ tiếu gõ": "Knock-knock noodle soup", "Quán khuya, ĐẠI LỘ NEON": "Late-night cart, NEON BOULEVARD",
	"Bóp còi một cái rồi hẵng giao.": "Honk once, then hand it over.",
	"Một xấp giấy tiền": "A stack of joss money", "Gốc đa, ĐƯỜNG NGHĨA ĐỊA": "The banyan tree, CEMETERY ROAD",
	"Giao xong chạy liền, đừng nán lại.": "Drop it and ride. Don't linger.",
	"Cơm tấm sườn bì chả": "Broken rice with grilled pork", "CHUNG CƯ 13/4, phòng 704": "APARTMENT 13/4, room 704",
	"Gõ BA tiếng thôi.": "Knock THREE times only.",
	"Đơn %d/4: %s → %s.  \"%s\"": "Order %d/4: %s → %s.  \"%s\"",
	"Có tiếng \"Ra liền...\" từ trong quán.": "A voice from the cart: \"Coming...\"",
	"Tin nhắn: \"Cho chị đi nhờ một đoạn nha.\"  Yên sau nặng xuống. ĐỪNG NGOÁI LẠI.": "Text: \"Give me a ride, would you?\"  The back seat sinks. DON'T LOOK BACK.",
	"Trên cầu có tiếng móng cào sắt phía sau. ĐỪNG DỪNG XE.": "Claws scraping iron behind you on the bridge. DON'T STOP.",
	"Yên sau nhẹ bẫng. Chị xuống rồi.": "The seat feels light again. She got off.",
	"Tiếng cào tắt hẳn. Thoát rồi.": "The scraping stops. You're clear.",
	"Rầm!": "Crash!",
	"Chưa ai ra. Bóp còi (Space) đi.": "Nobody's coming. Honk (Space).",
	"Tới nơi rồi. Bóp thắng (S) để giao.": "You've arrived. Brake (S) to deliver.",
	"CHUNG CƯ 13/4\n\nĐơn cuối đêm: phòng 704, tầng 7.": "APARTMENT 13/4\n\nLast order tonight: room 704, floor 7.",
	"GIAO HÀNG THẤT BẠI  ★☆☆☆☆\n\nCơm nguội rồi. Shipper cũng vậy.\n\nNhấn R để chạy lại (giữ số đơn đã giao)": "DELIVERY FAILED  ★☆☆☆☆\n\nThe food is cold. So is the rider.\n\nPress R to ride again (finished orders are kept)",
	"ĐƠN %d/4   ·   %s\n→ %s\nCòn %d m      %d km/h": "ORDER %d/4   ·   %s\n→ %s\n%d m left      %d km/h",
	# đơn ma
	"Chị đứng đợi ngay chợ. Đêm nay nhiều người giống chị lắm, chỉ đưa cho người CÓ BÓNG dưới chân nghe em.": "I'm waiting at the market. Lots of people look like me tonight. Only give it to the one WITH A SHADOW.",
	"Bóp còi MỘT cái thôi. Một tiếng là gọi người, hai tiếng là gọi thứ khác.": "Honk ONCE. One honk calls a person. Two calls something else.",
	"Đặt lên bàn thờ dưới gốc đa. Giao xong chạy liền, đừng nán lại, đừng đợi ai cám ơn.": "Leave it on the altar under the banyan. Then ride. Don't linger, don't wait for a thank-you.",
	"✉  Dặn thêm:\n": "✉  Extra note:\n",
	"Hai tiếng còi. Thứ ra nhận hủ tiếu không phải chủ quán.": "Two honks. What came for the noodles was not the owner.",
	"App mất định vị. Ba người cùng vẫy: \"Của chị nè em!\"\nĐọc lại lời dặn rồi dừng trước đúng người.": "GPS lost. Three people wave at once: \"That's mine!\"\nRead the note, then stop in front of the right one.",
	"Người đó đưa tay ra nhận...  (còn kịp chạy: W)": "They reach out for the bag...  (still time to flee: W)",
	"Người đó không có bóng.": "They had no shadow.",
	"Quán không có ai. Nồi nước vẫn sôi.": "The cart is empty. The broth is still boiling.",
	"Xấp giấy tự bốc cháy. Dưới mộ có thứ đang ngoi lên.\nCHẠY LIỀN!": "The paper bursts into flame. Something is climbing out of the graves.\nRIDE!",
	"Bạn nán lại dưới gốc đa.": "You lingered under the banyan.",
	"Thoát khỏi gốc đa.  Đơn 4/4: %s → %s.  \"%s\"": "You escaped the banyan.  Order 4/4: %s → %s.  \"%s\"",
	"GIAO HÀNG THẤT BẠI  ★☆☆☆☆\n\n%s\n\nNhấn R để chạy lại (giữ số đơn đã giao)": "DELIVERY FAILED  ★☆☆☆☆\n\n%s\n\nPress R to ride again (finished orders are kept)",
	# phố đông
	"Chạy kiểu gì vậy cha nội!": "What kind of riding is that!", "Ê! Nhìn đường chớ!": "Hey! Watch the road!",
	"Trời đất, muốn chết hả?": "Good grief, got a death wish?",
	"GÂU GÂU! Chó rượt. Rồ ga lên hoặc bóp còi (Space)!": "WOOF WOOF! A dog! Speed up or honk (Space)!",
	"Nó đớp trúng ống quần!": "It bit your trouser leg!", "Ẳng! Nó cụp đuôi chạy về.": "Yelp! It slinks away.",
	# tiền
	"VIỆN PHÍ CỦA MẸ   %s / %s      Đêm %d": "MOM'S HOSPITAL BILL   %s / %s      Night %d",
	"Khách trả gấp mười": "Customer paid tenfold", "Chủ quán dúi thêm": "The owner slipped you extra",
	"Tiền công đốt giấy": "Fee for the offering", "Đơn 704": "Room 704", "Phong bì ở tầng 13": "Envelope from floor 13",
	"Đền xe": "Repairs", "HẾT CA": "SHIFT OVER",
}

static var da_nap := false


static func nap(ma: String) -> void:
	if not da_nap:
		da_nap = true
		var t := Translation.new()
		t.locale = "en"
		for k: String in EN:
			t.add_message(k, EN[k])
		var them: Dictionary = load("res://them/ngon_ngu_nha.gd").EN
		for k: String in them:
			t.add_message(k, them[k])
		TranslationServer.add_translation(t)
	TranslationServer.set_locale(ma)
