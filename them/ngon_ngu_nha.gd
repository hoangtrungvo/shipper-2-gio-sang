extends RefCounted
## Bảng dịch phần trong chung cư, cốt truyện và menu.

const EN := {
	# chung cư, thang máy
	"Đơn cuối đêm. Phòng 704, tầng 7.": "Last order tonight. Room 704, floor 7.",
	"TẦNG 13": "FLOOR 13",
	"App báo: ĐÃ GIAO. Chị bán nước từng dặn: \"Thang dừng ở tầng không có nút thì đừng bước ra, đừng nhìn gương.\"": "App says: DELIVERED. The drink lady once warned you: \"If the lift stops at a floor with no button, don't step out, don't look in the mirror.\"",
	"Điện thoại rung: \"Em giao nhầm tầng rồi. Bước ra đây, chị nhận cho.\"": "Your phone buzzes: \"You've got the wrong floor, dear. Step out, I'll take it.\"",
	"Trong gương... có ai đứng sau lưng. ĐỪNG NHÌN!": "In the mirror... someone is behind you. DON'T LOOK!",
	"Cạch... cửa khép nửa chừng rồi bật ra. Bấm nữa!": "Clack... the doors shut halfway and spring back. Press again!",
	"Cốc cốc... \"Shipper tới rồi ạ!\"": "Knock knock... \"Delivery!\"",
	"Cốc cốc... Không ai trả lời.": "Knock knock... No answer.",
	"Cốc cốc... Bên trong có tiếng móng cào gỗ.": "Knock knock... Something scratches the wood inside.",
	"Lần thứ tư. Có tiếng gõ đáp lại... từ phía sau.": "The fourth time. Something knocks back... from behind you.",
	"Chưa giao xong. Về giờ là mất tiền đơn.": "Not delivered yet. Leave now and you lose the pay.",
	"Thang đang lên...": "The lift is coming up...",
	"Để đồ trước cửa. Xong. Về thôi.": "Food left at the door. Done. Go home.",
	"HẾT CA  ·  ĐƠN #704  %s\n\nThang xuống tới trệt. Bảng nút không có số 13.\nĐiện thoại báo một đơn mới: phòng 1304.\n\nNhấn R để chơi lại từ đầu": "SHIFT OVER  ·  ORDER #704  %s\n\nThe lift reaches the ground floor. There is no button 13.\nYour phone shows a new order: room 1304.\n\nPress R to play again",
	"GIAO HÀNG THẤT BẠI  ★☆☆☆☆\n\nKhách đánh giá: \"Shipper ở lại luôn rồi.\"\n\nNhấn R để chơi lại %s": "DELIVERY FAILED  ★☆☆☆☆\n\nCustomer review: \"The rider decided to stay.\"\n\nPress R to retry %s",
	"từ trong thang máy": "from inside the lift", "đơn này": "this order",
	"CHẠY! Về thang máy!  (giữ Shift)": "RUN! Back to the lift!  (hold Shift)",
	"2:%02d SÁNG   ·   ĐƠN #704\nCơm tấm sườn bì chả — 35.000đ\n\nGhi chú của khách:\n\"Gõ BA tiếng. Không ai mở thì\nđể đó. Đừng gõ lần thứ tư.\"": "2:%02d AM   ·   ORDER #704\nBroken rice, grilled pork — 35,000đ\n\nCustomer note:\n\"Knock THREE times. If nobody\nopens, leave it. Never a fourth.\"",
	"2:%02d SÁNG   ·   ĐANG XUỐNG TRỆT\n\nLời chị bán nước:\n\"Thang dừng ở tầng không có nút\nthì ĐỪNG BƯỚC RA,\nĐỪNG NHÌN GƯƠNG.\"": "2:%02d AM   ·   GOING DOWN\n\nThe drink lady said:\n\"If the lift stops at a floor\nwith no button, DON'T STEP OUT,\nDON'T LOOK IN THE MIRROR.\"",
	"[E] Đóng cửa": "[E] Close doors", "[E] Gõ cửa": "[E] Knock", "     [F] Đặt đồ xuống": "     [F] Leave the food",
	"[E] Gọi thang máy": "[E] Call the lift", "Bước vào thang!": "Get in the lift!",
	# cốt truyện
	"1 GIỜ 40 SÁNG\n\nTin nhắn từ bệnh viện:\n\"Mẹ anh/chị cần mổ trong tuần. Tạm ứng viện phí: 20.000.000đ.\"\n\nTrong ví còn đúng 35 ngàn.\nMẹ dặn: \"Khuya rồi thì đừng chạy nữa con.\"\n\nNhưng đơn đêm trả gấp mười.\n\n\n[ Enter — bật app nhận đơn ]": "1:40 AM\n\nA message from the hospital:\n\"Your mother needs surgery this week. Deposit due: 20,000,000đ.\"\n\nThere is exactly 35,000 in your wallet.\nMom said: \"When it gets late, stop riding, child.\"\n\nBut night orders pay tenfold.\n\n\n[ Enter — open the delivery app ]",
	"ĐỦ RỒI.\n\n%s\n\n6 giờ sáng, đóng viện phí xong.\nMẹ mở mắt, hỏi câu đầu tiên:\n\"Con ăn gì chưa?\"\n\n... Điện thoại lại rung: \"Đơn mới — tầng 13.\"\nBạn tắt máy.\n\n\n[ Enter — chơi lại từ đầu ]": "ENOUGH.\n\n%s\n\n6 AM, the bill is paid.\nMom opens her eyes. Her first words:\n\"Have you eaten?\"\n\n... Your phone buzzes: \"New order — floor 13.\"\nYou switch it off.\n\n\n[ Enter — play again ]",
	"Hết đêm %d.\n\nTrong ví: %s\nCòn thiếu: %s\n\nTối mai chạy tiếp.\n\n\n[ Enter ]": "Night %d is over.\n\nIn your wallet: %s\nStill needed: %s\n\nRide again tomorrow.\n\n\n[ Enter ]",
	# menu
	"2 GIỜ SÁNG": "2 A.M.", "Đêm nay chạy đủ tiền viện phí cho mẹ.": "Tonight, earn your mother's hospital bill.",
	"Nhận đơn": "Take orders", "Chạy tiếp": "Continue", "Chạy lại từ đầu": "New game", "Cách chơi": "How to play",
	"Ngôn ngữ: Tiếng Việt": "Language: English", "Toàn màn hình": "Fullscreen", "Nghỉ chạy": "Quit",
	"Quay lại": "Back", "Tạm dừng": "Paused", "Về màn hình chính": "Main menu",
	"● 1 đơn mới đang chờ": "● 1 new order waiting", "↑ ↓ chọn   ·   Enter nhận": "↑ ↓ select   ·   Enter confirm",
	"NGOÀI PHỐ\nW ga  ·  S thắng/lùi  ·  A D lái\nSpace bóp còi  ·  Q giữ để ngoái lại\nEnter bỏ qua tới chung cư (không được tiền)\n\nTRONG CHUNG CƯ\nWASD đi  ·  chuột nhìn  ·  Shift chạy\nE gõ cửa / bấm nút  ·  F đặt đồ\n\nR chơi lại  ·  Esc tạm dừng\n\nĐọc kỹ lời dặn của từng đơn.": "ON THE STREET\nW throttle  ·  S brake/reverse  ·  A D steer\nSpace horn  ·  hold Q to look back\nEnter skips to the apartment (no pay)\n\nINDOORS\nWASD walk  ·  mouse look  ·  Shift run\nE knock / press  ·  F leave the food\n\nR retry  ·  Esc pause\n\nRead every customer note carefully.",
	# giao diện mới: phiếu đơn, bản đồ, con dấu, thẻ tin nhắn ở menu
	"ĐƠN %d/4": "ORDER %d/4", "HOÀN ĐƠN": "RETURNED", "ĐANG GIAO": "ON DELIVERY", "ĐÃ GIAO": "DELIVERED",
	"TIN NHẮN TỪ KHÁCH": "MESSAGE FROM A CUSTOMER", "vừa xong": "just now",
	"ĐÊM KHÔNG NGỦ": "A SLEEPLESS NIGHT", "Đeo tai nghe để nghe rõ tiếng phố.": "Wear headphones to hear the street.",
}
