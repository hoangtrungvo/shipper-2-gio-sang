extends RefCounted
## 100 đơn, mỗi đơn một chuyện. Dòng: món | item | lời khách | note | chuyện sau khi giao | aftermath
## Nhóm theo luật: 0 thường · 1 gọi một tiếng còi · 2 chọn người có bóng · 3 giao xong chạy
##                 4 đừng ngoái lại · 5 im lặng đứng chờ

const KHO := [
	[ # 0 — thường
		"Cháo trắng hột vịt muối|Plain congee with salted egg|Bà nhà chú thèm cháo, chú già rồi không đi nổi.|My wife is craving congee. I'm too old to walk that far.|Ông cụ nhận hai tô. Bà mất từ Tết, đêm nào ông cũng gọi hai tô.|The old man takes two bowls. She passed at New Year; he still orders two.",
		"Bánh bao trứng muối|Salted-egg buns|Con trực đêm, đói xỉu rồi anh ơi.|Night shift. I'm about to faint.|Cô y tá ăn vội một cái, dúi cho bạn cái còn lại: \"Gửi mẹ anh.\"|The nurse eats one and hands you the other: \"For your mom.\"",
		"Sữa bột và tã|Formula and diapers|Con khóc quá, em không bỏ nó ở nhà một mình được.|The baby won't stop crying and I can't leave her alone.|Người mẹ trẻ đếm tiền lẻ hai lần rồi vẫn gửi dư năm chục.|The young mother counts her coins twice and still overpays.",
		"Thuốc hạ sốt|Fever medicine|Thằng nhỏ sốt bốn mươi độ, lẹ giùm chị.|My boy is at forty degrees. Please hurry.|Đứa nhỏ hạ sốt, ngủ mớ: \"Chú shipper có cô nào đi theo kìa.\"|The fever breaks. Half asleep, the boy says: \"A lady is following you.\"",
		"Bánh sinh nhật|Birthday cake|Đúng hai giờ sáng là sinh nhật nó.|His birthday starts at exactly two.|Chỉ có một người cha ngồi trước tấm hình, thắp nến rồi hát một mình.|A father sits before a framed photo, lights the candle and sings alone.",
		"Cà phê đá ba ly|Three iced coffees|Anh em bảo vệ canh công trình, buồn ngủ quá.|Three guards on a building site, falling asleep.|Chỉ thấy hai người. Họ nói: \"Thằng Út đang đi tuần, cứ để đó.\"|Only two are there. \"The third is on patrol. Leave it.\"",
		"Mì gói một thùng|A box of instant noodles|Tụi em sinh viên, cuối tháng, góp tiền mãi mới đủ.|Students, end of month. We pooled every coin.|Cả phòng trọ đứng dậy cảm ơn. Bạn nhớ hồi mình cũng vậy.|The whole room stands up to thank you. You remember being them.",
		"Dầu gió và cao dán|Balm and pain patches|Lưng chú đau quá, mai còn đạp xích lô.|My back is killing me and I pedal again tomorrow.|Bác xích lô hỏi mẹ bạn bệnh gì, rồi im lặng rất lâu.|The cyclo driver asks about your mother, then is silent a long while.",
		"Cơm chay|Vegetarian rice|Mùng một mà chị quên nấu.|It's the first of the lunar month and I forgot to cook.|Chị bảo: \"Làm con có hiếu thì đêm đi đường đỡ bị phá.\"|She says: \"A good child gets bothered less on night roads.\"",
		"Pin và đèn cầy|Batteries and candles|Cúp điện cả dãy, nhà có người già sợ tối.|Blackout on the whole row, and grandma fears the dark.|Bà cụ nắm tay bạn: \"Ấm. Còn ấm là còn sống.\"|Grandma holds your hand: \"Warm. Warm means alive.\"",
		"Hủ tiếu khô|Dry noodles|Anh đang kẹt viết đồ án, đừng để tô nó trương.|Deadline night. Don't let the noodles go soggy.|Cậu sinh viên vừa ăn vừa khóc vì nộp kịp.|The student eats and cries: he submitted on time.",
		"Hoa huệ trắng|White lilies|Sáng mai giỗ, giờ mới nhớ ra.|The memorial is in the morning and I only just remembered.|Người khách cắm hoa trước một tấm ảnh rất giống bạn. Chỉ là giống thôi.|She arranges them before a photo that looks like you. Only looks like you.",
		"Gà rán cho chó|Fried chicken for the dog|Con Mực già rồi, cho nó ăn bữa ngon.|Old Muc deserves one good meal.|Con chó vẫy đuôi với bạn, rồi sủa dữ vào khoảng trống sau lưng.|The dog wags at you, then barks hard at the empty space behind you.",
		"Khăn giấy và băng cá nhân|Tissues and bandages|Em té, hông có sao, đừng hỏi.|I fell. I'm fine. Don't ask.|Bạn không hỏi. Cô ấy đứng ở cửa một lúc: \"Cảm ơn vì đã không hỏi.\"|You don't ask. At the door she says: \"Thanks for not asking.\"",
		"Bún bò đặc biệt|Special beef noodle soup|Con đi làm xa mới về, má ngủ rồi, thèm quá.|Just got home from far away. Mom's asleep and I'm starving.|Đèn trong nhà bật. Tiếng người mẹ: \"Sao không kêu má nấu?\" Bạn đứng nghe hơi lâu.|A light comes on. \"Why didn't you ask me to cook?\" You listen a bit too long.",
		"Áo mưa|A raincoat|Mắc mưa ngoài này, tiệm đóng hết.|Stuck in the rain and every shop is shut.|Ông khách mặc vào rồi đi thẳng xuống đường, mưa không hề đọng trên áo.|He puts it on and walks off. The rain never beads on it.",
		"Xôi gà|Chicken sticky rice|Ba đi biển sắp về, để sẵn cho ba.|Dad's boat is due. I want it ready.|Cô bé đợi bên cửa sổ. Bà nội lắc đầu khẽ, vẫn trả tiền.|The girl waits at the window. Her grandmother shakes her head, and pays anyway.",
		"Nhang muỗi|Mosquito coils|Muỗi cắn quá, ngủ hổng được.|The mosquitoes won't let me sleep.|Người khách không có vết muỗi đốt nào. Bạn không hỏi thêm.|There isn't a single bite on them. You don't ask.",
		"Trà gừng nóng|Hot ginger tea|Mưa lạnh, cho người ngoài đường đỡ run.|Cold rain. Something to stop the shaking.|Khách đưa lại ly: \"Của em đó. Chạy đêm nhớ giữ ấm.\"|They hand the cup back: \"It's yours. Stay warm out there.\"",
		"Vé số còn lại|Unsold lottery tickets|Cô mua hết cho con bé bán vé số nó về ngủ.|I'm buying them all so the ticket girl can go home.|Một tờ trong đó trúng giải khuyến khích. Cô bảo bạn giữ lấy.|One wins a small prize. She tells you to keep it.",
	],
	[ # 1 — một tiếng còi
		"Hủ tiếu đêm|Midnight noodles|Quán tắt đèn chứ chủ còn thức.|The lights are off but the owner is up.|Ông chủ bước ra, tay còn ướt: \"Đúng một tiếng. Khéo lắm.\"|The owner steps out, hands wet: \"Just the one. Good.\"",
		"Lá trầu và cau|Betel and areca|Bà điếc một bên, còi to là bà nghe.|Grandma's half deaf. She'll hear a horn.|Bà cụ têm một miếng trầu, bảo ngậm đi cho đỡ lạnh.|She folds you a betel quid against the cold.",
		"Đồ nghề sửa khóa|Locksmith tools|Anh kẹt trong tiệm, cửa cuốn hư.|I'm stuck inside my shop. Shutter's jammed.|Cửa cuốn kéo lên. Tiệm bỏ hoang từ lâu, tiền để sẵn trên quầy.|The shutter rises on a long-abandoned shop. Cash waits on the counter.",
		"Phở tái mang về|Rare beef pho to go|Em nằm gác, bóp còi em thả giỏ xuống.|I'm up in the loft. Honk and I'll lower a basket.|Cái giỏ kéo lên nặng hơn lúc thả xuống.|The basket feels heavier going up than coming down.",
		"Bình ga mini|A small gas canister|Đang nấu dở thì hết ga.|Ran out halfway through cooking.|Nồi trên bếp sôi sùng sục. Chị bảo là cám heo. Nhà không có heo.|A pot bubbles. \"Pig feed,\" she says. There is no pig.",
		"Dây đàn cò|Fiddle strings|Đứt dây giữa đám, người ta đang đợi.|A string snapped mid-wake. They're waiting.|Tiếng đàn cò vang lên ngay khi bạn quay xe. Cả xóm không ai ra.|The fiddle starts as you turn around. Not one neighbour comes out.",
		"Cá kho tộ|Caramel clay-pot fish|Chồng chị đi ca về khuya, chị ngủ quên.|My husband's due off shift and I dozed off.|Chị mở cửa, mắt đỏ hoe: \"Tưởng là ảnh bóp còi.\"|She opens with red eyes: \"I thought it was him honking.\"",
		"Lồng chim|A bird cage|Con nhồng của chú sổng, nó về rồi, thiếu lồng.|My myna escaped and came back. Need a cage.|Con nhồng nhại tiếng bạn: \"Mẹ ơi con sắp đủ rồi.\" Bạn chưa hề nói câu đó ở đây.|The bird mimics you: \"Mom, almost enough.\" You never said that here.",
		"Thuốc bắc|Herbal medicine|Thầy lang ngủ phía sau, gọi một tiếng thôi.|The healer sleeps out back. One call only.|Ông thầy bắt mạch cho bạn: \"Khỏe. Nhưng có người đang mượn hơi.\"|He takes your pulse: \"Healthy. But someone is borrowing your breath.\"",
		"Đá cây|A block of ice|Gấp lắm, trời nóng, để lâu không được.|Urgent. It can't wait in this heat.|Đêm nay trời lạnh. Bạn không hỏi họ ướp cái gì.|The night is cold. You don't ask what needs icing.",
		"Bánh mì chả|Pork roll sandwiches|Tổ hốt rác tụi chị nghỉ tay ở góc này.|Our sweeping crew rests on this corner.|Các chị chia bạn nửa ổ, kể chỗ nào trong phố đừng dừng xe.|They share a half loaf and tell you where never to stop.",
		"Sợi chỉ đỏ|Red thread|Đứa nhỏ khóc đêm, bà ngoại biểu buộc chỉ.|The baby cries at night. Grandma says tie a red thread.|Đứa bé nín ngay khi bạn tới, cười với chỗ ngay cạnh bạn.|The baby stops as you arrive and smiles at the spot beside you.",
		"Chè đậu trắng|White bean pudding|Anh hứa mua cho ẻm, trễ mất rồi.|I promised her this and I'm late.|Anh đứng ăn một mình: \"Trễ hai năm.\"|He eats it standing alone: \"Two years late.\"",
		"Dép tổ ong|Honeycomb sandals|Dép bị chó tha, giờ đi chân đất nè.|A dog took my sandals. I'm barefoot.|Bàn chân ông khách quay ra sau. Ông cười: \"Tại mang dép ngược.\"|His feet point backwards. \"Wore them wrong way,\" he laughs.",
		"Radio cũ|An old radio|Chú sửa radio, sửa xong giao trả khách giùm.|Repaired radio, please return it for me.|Radio tự bật: bản tin tìm người, đọc đúng biển số xe bạn.|It switches itself on: a missing-person bulletin reading your plate.",
		"Cơm cháy chà bông|Crispy rice with pork floss|Khuya rồi còn đánh cờ, đói.|Still playing chess, and hungry.|Bàn cờ chỉ có một ông. Ông hỏi bạn đi nước nào giùm đối thủ.|Only one player. He asks you to move for his opponent.",
	],
	[ # 2 — người có bóng
		"Trà sữa trân châu|Bubble tea|Chị mặc áo trắng, đứng đợi. Đêm nay ai cũng áo trắng.|I'm in white. Tonight everyone is.|Chị khách thở phào: \"Hai đứa kia theo chị từ bến xe.\"|She exhales: \"Those two followed me from the bus station.\"",
		"Chìa khóa nhà|House keys|Anh quên chìa khóa ở tiệm, mang qua giùm.|I left my keys at the shop.|Anh khách cầm chìa: \"May quá. Đưa nhầm là tụi nó vô nhà anh.\"|\"Lucky. Hand it wrong and they'd be in my house.\"",
		"Phong bì tiền hụi|Savings club envelope|Tiền của cả xóm, đừng đưa lộn người.|The whole block's money. Wrong hands and it's gone.|Cô chủ hụi đếm đủ, chia bạn một tờ: \"Người thật thì mới biết đếm.\"|She counts it and gives you a note: \"Only the living count right.\"",
		"Giỏ cam thăm bệnh|A get-well basket|Chị đi thăm má, đứng đợi em.|Visiting my mother. I'll wait for you.|Chị bóc cho bạn một trái: \"Mang về cho mẹ em.\"|She hands you an orange: \"Take it to yours.\"",
		"Váy cưới sửa gấp|A rush-altered wedding dress|Sáng đám cưới, em đứng ngoài chờ.|The wedding is in the morning. I'm waiting outside.|Cô dâu ôm cái váy khóc. Hai \"cô dâu\" kia vẫn đứng cười.|The bride hugs the dress and weeps. The other two keep smiling.",
		"Máy đo huyết áp|A blood pressure monitor|Ba chú mệt, chú đứng đón đầu đường.|Dad's unwell. I'll meet you on the road.|Chú khách chạy đi ngay, quên cả tiền thối.|He runs off at once and forgets his change.",
		"Gấu bông|A teddy bear|Bố hứa với con gái, đừng đưa cho người lạ giống bố.|I promised my daughter. Don't give it to my lookalikes.|Anh ôm con gấu: \"Tụi nó cũng muốn dỗ con bé.\"|\"Those things wanted to tuck her in too.\"",
		"Hộp cơm nhà|A home-packed meal|Mẹ nhờ mang cho con trai đi làm đêm.|A mother's lunchbox for her night-shift son.|Anh con trai ăn một miếng, nghẹn: \"Đúng mùi mẹ nấu.\"|He takes a bite and chokes up: \"That's her cooking.\"",
		"Sổ hộ khẩu photo|Photocopied documents|Mai nộp sớm, cần đúng người ký nhận.|Due first thing. The right person must sign.|Người thật ký tên. Hai người kia cũng ký, bằng cùng một nét chữ.|The real one signs. The others sign too, in identical handwriting.",
		"Nhẫn đi hàn|A repaired ring|Tiệm vàng hàn xong, chị đợi ngoài đường.|The goldsmith is done. I'm outside.|Chiếc nhẫn vừa khít. Hai bàn tay kia không có vân.|The ring fits. The other hands had no prints.",
		"Bánh tét|Sticky rice cake|Anh em ruột ba đứa, nhưng hai đứa mất rồi.|We were triplets. Two of us are gone.|Anh bẻ bánh làm ba, để hai phần xuống đất.|He breaks the cake in three and sets two pieces on the ground.",
		"Hồ sơ xin việc|A job application|Em phỏng vấn sớm, đứng đợi dưới đèn.|Early interview. I'm under the lamp.|Cô cảm ơn: \"Tuần sau em đi làm, hết phải đứng đường khuya.\"|\"I start next week. No more late street corners.\"",
		"Kính cận|Eyeglasses|Không có kính chị không thấy gì, em tự tìm chị nha.|I can't see without them. You'll have to find me.|Đeo kính vào, chị nhìn hai người kia rồi bỏ chạy không nói gì.|Glasses on, she looks at the other two and flees without a word.",
		"Nồi lẩu mang đi|Takeaway hotpot|Nhậu dang dở, ra đầu đường đón.|Mid-drinks. Coming out to get it.|Anh khách say mà tỉnh hẳn: \"Nãy giờ bàn anh có ba thằng giống anh.\"|He sobers up fast: \"There were three of me at the table.\"",
		"Điện thoại bỏ quên|A forgotten phone|Gọi số này là tôi, đưa tận tay.|It's mine. Put it in my hand.|Điện thoại đổ chuông, người gọi hiện tên chính chủ.|The phone rings. The caller ID is the owner's own name.",
		"Thuốc của ông nội|Grandpa's pills|Cháu đứng đợi, ông ở nhà một mình.|I'm waiting. Grandpa is home alone.|Cậu bé cầm thuốc chạy, ngoái lại: \"Chú đừng nhìn hai đứa đó.\"|Running off, the boy calls: \"Don't look at those two.\"",
	],
	[ # 3 — giao xong chạy
		"Giấy tiền vàng bạc|Joss money|Đặt xuống đó. Tiền công để sẵn.|Set it down there. Your fee is waiting.|Tiền công nằm dưới hòn đá, tiền thật.|Your fee is under a stone. Real notes.",
		"Đầu heo quay|A roast pig's head|Cúng cô hồn, đặt rồi đi, đừng coi người ta giành.|Offering for hungry ghosts. Don't watch them fight over it.|Sau lưng có tiếng nhai. Bạn không quay đầu.|Chewing behind you. You don't turn.",
		"Áo giấy|Paper clothes|Trời mưa, người ta lạnh.|It's raining. They're cold.|Trong gương chiếu hậu, mấy cái áo đứng dậy.|In the mirror, the paper clothes stand up.",
		"Gạo muối|Rice and salt|Rải xong là đi. Đừng đếm.|Scatter it and leave. Don't count.|Nghe tiếng ai đếm từng hạt, đếm tới tên bạn.|Someone counts the grains, and gets to your name.",
		"Con gà trống|A live rooster|Thầy cần gấp. Thả gà rồi chạy.|The shaman needs it. Drop the rooster and go.|Con gà gáy lúc hai giờ sáng. Tiếng gáy tắt nửa chừng.|The rooster crows at 2 a.m. The crow stops halfway.",
		"Hình nhân giấy|A paper effigy|Người thế mạng đó. Giao rồi đừng ngó mặt nó.|A stand-in for a life. Don't look at its face.|Hình nhân quay đầu theo đèn hậu.|The effigy turns its head after your tail light.",
		"Rượu đế một can|A can of rice wine|Mấy ổng đợi lâu, cáu rồi.|They've waited long. They're testy.|Năm cái ly tự đầy. Cái thứ sáu đẩy về phía bạn.|Five cups fill themselves. A sixth slides your way.",
		"Bài vị mới khắc|A new memorial tablet|Đặt xuống, đừng đọc tên.|Set it down. Don't read the name.|Bạn lỡ thấy một chữ. Trùng tên đệm của bạn.|You glimpse one word. It's your middle name.",
		"Sợi tóc gói giấy đỏ|Hair wrapped in red paper|Đồ của người ta, trả lại. Đừng hỏi của ai.|It belongs to someone. Return it. Don't ask who.|Gió bung gói giấy. Tóc dài ra theo bánh xe bạn.|The paper bursts open. The hair grows after your wheels.",
		"Chuông đồng|A bronze bell|Chùa bỏ hoang, treo lên rồi đi trước khi nó kêu.|Abandoned shrine. Hang it and leave before it rings.|Chuông kêu một tiếng khi bạn vừa đủ xa.|It rings once, just as you get far enough.",
		"Bát hương vỡ đã hàn|A mended incense bowl|Hàn lại rồi, trả về chỗ cũ.|It's mended. Put it back.|Vết hàn nứt lại ngay. Có người không vừa ý.|The seam splits again. Someone is not satisfied.",
		"Cây đèn dầu|An oil lamp|Soi đường cho người ta về. Đừng đi chung.|It lights their way home. Don't walk with them.|Ngọn đèn cháy xanh, một hàng bóng lũ lượt theo nó.|It burns blue and a line of shadows follows it.",
		"Đôi guốc mộc|Wooden clogs|Cô ấy đi chân đất lâu rồi.|She's been barefoot a long time.|Tiếng guốc lóc cóc đuổi theo một đoạn.|The clogs clack after you for a while.",
		"Xe máy giấy|A paper motorbike|Bạn nó đi sau, cần xe.|His friend follows and needs a ride.|Chiếc xe giấy nổ máy.|The paper bike starts its engine.",
		"Quan tài tí hon|A tiny coffin|Đồ trấn yểm. Đặt đúng chỗ rồi biến.|A warding charm. Place it and vanish.|Nắp hộp bật. Bên trong là mẩu hóa đơn có tên bạn.|The lid pops. Inside is a receipt with your name.",
		"Mâm cúng đầy đủ|A full offering tray|Trễ giờ lành rồi, đặt lẹ.|The good hour is passing. Quickly.|Đũa trên mâm đồng loạt dựng đứng.|Every chopstick on the tray stands upright.",
	],
	[ # 4 — đừng ngoái lại
		"Áo dài mới may|A newly tailored áo dài|Nhận rồi em đi nhờ một khúc, đừng nhìn em thay đồ.|I'll ride with you a bit. Don't watch me change.|Sau lưng tiếng lụa sột soạt, rồi nhẹ bẫng.|Silk rustles behind you, then the weight is gone.",
		"Bó sen|A lotus bunch|Chị lên chùa sớm, cho quá giang.|Going to the pagoda early. Give me a lift.|Yên sau còn lại một cánh sen khô.|One dry petal is left on the seat.",
		"Vali cũ|An old suitcase|Lấy đồ xong đưa cô ra đầu đường.|Take the case, then take me to the corner.|Vali nhẹ tênh. Yên sau thì nặng trĩu.|The case weighs nothing. The back seat sags.",
		"Đàn guitar đứt dây|A guitar with a broken string|Anh đi diễn về, cho ké, đừng quay lại nhé.|Gig's over. Lend me a seat. Don't turn around.|Có tiếng ngân nga sau gáy suốt đoạn đường.|Humming at the nape of your neck the whole way.",
		"Cặp sách học sinh|A school bag|Cháu học thêm về trễ, má biểu đi nhờ chú shipper.|Late from tutoring. Mom said ask the delivery man.|Xuống xe, thằng bé để lại bài văn: \"Tả người lái xe\".|He leaves an essay behind: \"Describe your driver.\"",
		"Bao gạo năm ký|Five kilos of rice|Bà già xách không nổi, cho bà đi cùng.|Too heavy for an old woman. Take me too.|Bao gạo vơi một nửa. Bà cảm ơn rối rít.|The sack is half empty. She thanks you over and over.",
		"Nón bảo hiểm thứ hai|A second helmet|Em đội vào rồi anh chở, đừng soi em.|I'll put it on and you drive. No peeking.|Cái nón còn lại trên yên, bên trong ướt.|The helmet sits on the seat, wet inside.",
		"Đôi giày cao gót|High heels|Chân đau, chở chị một đoạn.|My feet hurt. Drive me a little.|Lúc chị xuống, đôi giày vẫn nằm nguyên trong hộp.|When she gets off, the shoes are still in the box.",
		"Lồng đèn trung thu|A mid-autumn lantern|Con muốn đi một vòng thắp đèn.|I want one lap with my lantern lit.|Ánh đèn đỏ sau lưng tắt dần. Có tiếng cười.|The red glow behind you fades. Someone giggles.",
		"Thư tay|A handwritten letter|Đọc thư xong chị nhờ chở đi tìm người viết.|Once I read it, take me to find the writer.|Lá thư ướt nhoè, chỉ đọc được chữ \"đừng đợi\".|The ink has run. Only \"don't wait\" survives.",
		"Khăn len|A wool scarf|Lạnh quá, cho đi nhờ, đừng hỏi đi đâu.|So cold. Give me a ride and don't ask where.|Cái khăn quấn trên tay lái lúc nào không hay.|The scarf is wound around your handlebar.",
		"Hũ mắm|A jar of fish paste|Xe buýt không cho lên, em chở giùm cả người cả hũ.|No bus will take this. Carry me and the jar.|Mùi mắm át một mùi khác.|The fish paste covers another smell.",
		"Gương cầm tay|A hand mirror|Soi một chút rồi đi, anh đừng nhìn ké.|I'll check my face on the way. Don't look.|Mặt gương nứt. Bạn thấy may là mình không nhìn.|The glass is cracked. You're glad you didn't look.",
		"Máy may mini|A small sewing machine|Dời đồ ban đêm, chở dùm cô.|Moving house at night. Help an old seamstress.|Lưng áo bạn được vá từ lúc nào.|The tear in your jacket has been stitched.",
		"Bịch quần áo cũ|A bag of old clothes|Đồ của chồng, chị đem cho, đi cùng chị.|My husband's things. Ride with me to give them away.|Có hai người ngồi sau. Chị chỉ nói tới một.|There are two on the back. She mentions only one.",
		"Chậu mai con|A small apricot sapling|Cây này chỉ chịu đi đêm, tôi ôm nó.|This tree only travels at night. I'll hold it.|Cây ra một bông vàng giữa tháng mưa.|It puts out one yellow bloom in the rains.",
	],
	[ # 5 — im lặng đứng chờ
		"Sữa nóng|Warm milk|Em bé mới ngủ, đừng còi.|The baby just fell asleep. No horn.|Cánh cửa hé, một bàn tay run run nhận sữa, ra dấu cảm ơn.|The door cracks and a tired hand signs thank you.",
		"Thuốc ngủ thảo dược|Herbal sleep aid|Cả nhà mất ngủ một tuần, đừng làm ồn.|Nobody here has slept in a week. Quiet.|Ông khách thì thầm: \"Tiếng động là nó tỉnh.\"|\"Noise wakes it,\" he whispers.",
		"Cháo cho người bệnh|Sickroom porridge|Má chị mới chợp mắt.|Mom has only just dozed off.|Chị ngồi bệt ngoài hiên khóc không thành tiếng. Bạn hiểu.|She sits on the step, crying without a sound. You understand.",
		"Đèn pin|A flashlight|Có người đang rình, đừng báo nó biết.|Someone is watching. Don't announce yourself.|Đèn pin rọi lên mái. Cái gì đó trèo đi rất nhanh.|The beam finds the roof. Something scurries off.",
		"Bẫy chuột|Rat traps|Chuột to lắm, nghe tiếng là nó trốn.|Huge rat. One sound and it hides.|Tiếng bẫy sập. Tiếng kêu không phải của chuột.|The trap snaps. That is not a rat's scream.",
		"Nước thánh một chai|A bottle of holy water|Đừng gọi tên tôi ngoài đường.|Do not call my name in the street.|Khách vẩy một ít lên xe bạn, nước bốc khói.|They flick some on your bike. It steams.",
		"Băng dán cửa sổ|Window tape|Dán kín trước khi nó nghe ra nhà có người.|Seal up before it hears someone's home.|Từng ô kính tối dần, trừ một ô có bàn tay bên ngoài.|Pane by pane goes dark, except one with a hand outside.",
		"Sách cho người mù|A braille book|Ông ghét tiếng còi, đứng đó ông biết.|He hates horns. Stand there; he'll know.|Ông lão: \"Hai người tới hả?\" Bạn đi một mình.|\"Two of you?\" asks the blind man. You came alone.",
		"Bánh ú|Pyramid rice dumplings|Nội ngủ võng ngoài cửa, đừng thức nội.|Grandma's asleep in the hammock. Let her be.|Võng vẫn đưa đều dù trên đó không có ai.|The hammock keeps swinging with no one in it.",
		"Lọ keo|A tube of glue|Tượng nhà bể, dán trước khi ổng biết.|The statue broke. Fix it before he notices.|Tượng ông Địa nháy mắt với bạn.|The little earth god winks at you.",
		"Dầu nóng|Warming oil|Đứng yên đợi, chồng chị khó ngủ.|Wait quietly. My husband sleeps light.|Trong nhà có tiếng ngáy. Chị là góa phụ, hàng xóm nói vậy.|Snoring inside. The neighbours say she's a widow.",
		"Cá vàng trong bịch|A goldfish in a bag|Cá yếu tim, ồn là chết.|It's a nervous fish. Noise kills it.|Con cá quay tròn, luôn hướng đầu về phía sau lưng bạn.|The fish circles, always facing behind you.",
		"Bông gòn|Cotton wool|Nhét tai ngủ, đêm nào cũng nghe hát.|For my ears. Someone sings every night.|Khách nhét tai xong mỉm cười. Bạn bắt đầu nghe tiếng hát.|Ears plugged, they smile. You start to hear singing.",
		"Ổ khóa mới|A new padlock|Đừng gõ, đừng còi, tôi nhìn qua khe.|No knocking, no horn. I'm watching the gap.|Khóa bấm từ bên trong. Rồi một tiếng bấm nữa từ bên ngoài.|It clicks shut inside. Then another click, outside.",
		"Trái dừa tươi|A fresh coconut|Bệnh nhân đang truyền nước, khẽ thôi.|Patient on a drip. Softly.|Anh khách cắm ống hút, đưa vào khoảng tối cho ai đó uống trước.|He offers the first sip to the dark.",
		"Thư bảo đảm|Registered mail|Người nhận sợ tiếng xe. Tắt ga đứng đợi.|The recipient fears engines. Stop and wait.|Phong bì từ bệnh viện cũ, đóng dấu mười năm trước.|An envelope from an old hospital, stamped ten years ago.",
		"Xôi đậu phộng|Peanut sticky rice|Con chó nhà bên sủa là cả xóm dậy.|Wake the neighbour's dog and the block wakes.|Con chó không sủa. Nó đang nhìn lên cây, run.|The dog doesn't bark. It's staring up a tree, shaking.",
	],
]


# ---------- luật, địa điểm, tiền công ----------
const TRA := [500_000, 1_000_000, 1_500_000, 1_500_000, 1_000_000, 1_000_000]   # theo luật
const LUAT := ["",
	"Tới nơi bóp còi MỘT tiếng rồi chờ. Tiếng thứ hai là gọi thứ khác.",
	"Chỉ đưa cho người CÓ BÓNG dưới chân.",
	"Giao xong CHẠY NGAY, đừng nán lại.",
	"Giao xong khách đi nhờ một khúc. ĐỪNG NGOÁI LẠI.",
	"ĐỪNG bóp còi. Tới nơi đứng yên chờ ba giây."]
const LUAT_EN := ["",
	"Honk ONCE when you arrive, then wait. A second honk calls something else.",
	"Only hand it to the one WITH A SHADOW.",
	"Once delivered, RIDE AWAY. Don't linger.",
	"After delivery they ride with you a while. DON'T LOOK BACK.",
	"DON'T honk. Stop there and wait three seconds."]
# [từ nút, tới nút, khu]
const DOAN := [[0, 0, 1, 0, "cho"], [1, 0, 2, 0, "hem"], [0, 1, 1, 1, "neon"], [1, 1, 2, 1, "neon"], [0, 2, 1, 2, "mo"], [1, 2, 2, 2, "hem"],
	[0, 0, 0, 1, "hem"], [0, 1, 0, 2, "mo"], [1, 0, 1, 1, "hem"], [1, 1, 1, 2, "neon"], [2, 0, 2, 1, "cau"], [2, 1, 2, 2, "cho"]]
const TEN_NOI := {"hem": ["Số %d, HẺM CŨ", "No. %d, OLD ALLEY"], "neon": ["Quán %d, ĐẠI LỘ NEON", "Shop %d, NEON BOULEVARD"],
	"cho": ["Sạp %d, CHỢ ĐÊM", "Stall %d, NIGHT MARKET"], "cau": ["Trụ %d, CẦU SẮT", "Pier %d, IRON BRIDGE"],
	"mo": ["Cột mốc %d, ĐƯỜNG NGHĨA ĐỊA", "Marker %d, CEMETERY ROAD"]}

# 10 nơi mới: nhánh đường chạy ra khỏi lưới phố — [khu, nút i, j, hướng x, hướng bắc, tên, tên Anh]
const VUNG := [
	["vien", 1, 0, 0, -1, "BỆNH VIỆN", "THE HOSPITAL"],
	["hom", 0, 0, 0, -1, "TRẠI HÒM", "COFFIN ROW"],
	["ben", 2, 0, 0, -1, "BẾN ĐÒ", "THE FERRY LANDING"],
	["benxe", 0, 0, -1, 0, "BẾN XE KHUYA", "THE NIGHT BUS STOP"],
	["xang", 2, 0, 1, 0, "CÂY XĂNG CŨ", "THE OLD GAS STATION"],
	["tro", 0, 1, -1, 0, "XÓM TRỌ", "THE BOARDING HOUSES"],
	["cvien", 2, 1, 1, 0, "CÔNG VIÊN HOANG", "THE DEAD FUNFAIR"],
	["ray", 0, 2, -1, 0, "GA XÉP", "THE HALT STATION"],
	["chua", 0, 2, 0, 1, "CHÙA HOANG", "THE RUINED PAGODA"],
	["truong", 2, 2, 0, 1, "TRƯỜNG CŨ", "THE OLD SCHOOL"],
]
const XA := 100.0                # từ ngã tư tới giữa sân

static var da_dich := false


# 24 chỗ giao: {ten, ten_en, o, h (dọc đường), khu}
static func noi() -> Array:
	var ra: Array = []
	var so := 3
	for d: Array in DOAN:
		var a := Vector3((d[0] - 1) * 120.0, 0, -d[1] * 120.0)
		var b := Vector3((d[2] - 1) * 120.0, 0, -d[3] * 120.0)
		for k: float in [0.34, 0.66]:
			so += 7
			var mau: Array = TEN_NOI[d[4]]
			ra.append({"ten": mau[0] % so, "ten_en": mau[1] % so, "o": a.lerp(b, k), "h": (b - a).normalized(), "khu": d[4]})
	for v: Array in VUNG:
		var n := Vector3((v[1] - 1) * 120.0, 0, -v[2] * 120.0)
		var h := Vector3(v[3], 0, -v[4])
		for m: Array in [[XA / 2.0, "Đường vào %s", "Road to %s"], [XA, "Bên trong %s", "Inside %s"]]:
			ra.append({"ten": m[1] % v[5], "ten_en": m[2] % v[6], "o": n + h * m[0], "h": h, "khu": v[0], "moi": v[0]})
	return ra


static func nap_dich() -> void:
	if da_dich:
		return
	da_dich = true
	var t := Translation.new()
	t.locale = "en"
	for nhom: Array in KHO:
		for dong: String in nhom:
			var c := dong.split("|")
			t.add_message(c[0], c[1])
			t.add_message(c[2], c[3])
			t.add_message(c[4], c[5])
	for i in range(1, LUAT.size()):
		t.add_message(LUAT[i], LUAT_EN[i])
	for n: Dictionary in noi():
		t.add_message(n.ten, n.ten_en)
	t.add_message("Khách trả công", "Customer paid")
	for v: Array in VUNG:
		t.add_message(v[5], v[6])
	t.add_message("Chưa ai ra. Bóp còi một tiếng (Space).", "Nobody yet. Honk once (Space).")
	t.add_message("Đứng yên chờ...", "Wait, don't move...")
	t.add_message("Tiếng còi làm thứ trong nhà tỉnh giấc.", "Your horn woke what was inside.")
	t.add_message("Yên sau nặng xuống. ĐỪNG NGOÁI LẠI.", "The back seat sinks. DON'T LOOK BACK.")
	t.add_message("Thoát rồi.", "You're clear.")
	t.add_message("Bạn nán lại quá lâu.", "You lingered too long.")
	t.add_message("App mất định vị. Ba người cùng vẫy. Nhìn dưới chân họ.", "GPS lost. Three people wave. Look at their feet.")
	TranslationServer.add_translation(t)
