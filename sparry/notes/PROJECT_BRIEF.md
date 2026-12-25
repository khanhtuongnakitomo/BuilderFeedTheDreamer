# Sparry: Project Brief

> **Trạng thái:** đề xuất ý tưởng ban đầu (v0.4), 24/12/2026.
> **Bối cảnh:** VNPT AI Hackathon 2026, Track 1, Team Doomer.
> **Tài liệu nền:** `Sparry_Bao_cao_NCKH.pdf` chỉ là bản baseline và sẽ được sửa nhiều. Chỗ nào khác nhau thì theo brief này.
> **Chi tiết kỹ thuật:** [AI_METHODOLOGY_AND_ARCHITECTURE.md](AI_METHODOLOGY_AND_ARCHITECTURE.md).
> Chưa có code, khảo sát hay số đo. Dấu [GĐ] là giả định, cần chỉnh sau khi thử với người dùng thật.

## 1. Tóm tắt

**Sparry là nền tảng vấn đáp AI: sinh viên dùng để hiểu thật bài mình làm, giảng viên dùng để kiểm tra sinh viên hiểu đến đâu.**

### Elevator pitch

> Code chạy được chưa chắc sinh viên đã hiểu nó. **Sparry là nền tảng vấn đáp AI, hỏi sinh viên về chính bài họ vừa làm.**
>
> Khi **học**, Sparry hỏi tại sao dùng hàm này, bỏ đi thì sao. Trả lời tốt thì hỏi sâu hơn. Bí thì gợi ý, giảng lại, rồi hỏi lại theo cách khác.
>
> Khi **kiểm tra**, sinh viên vấn đáp trong màn hình khóa. Giảng viên nhận được điểm đề xuất của từng người kèm bằng chứng, rồi tự quyết định kết quả.
>
> **Làm xong bài mới là một nửa. Giải thích được mới là hiểu.**

## 2. Vấn đề

- **Sinh viên** làm xong bài rất nhanh, nhất là khi có AI giúp, nhưng không giải thích được vì sao bài chạy.
- **Giảng viên** không còn biết chắc bài nộp phản ánh năng lực thật, còn vấn đáp từng người thì tốn nhiều thời gian.

## 3. Người dùng và mục đích

| | Sinh viên | Giảng viên |
|---|---|---|
| **Cần gì** | Hiểu bài, biết mình hổng chỗ nào | Biết sinh viên hiểu thật hay không |
| **Nhận được** | Chủ đề nên học, câu hỏi, gợi ý, lời giảng, bản đồ mức hiểu | Nội dung vấn đáp, điểm đề xuất, bằng chứng, số lần rời màn hình |

- **Mục đích chính:** học và hiểu bài.
- **Mục đích phụ:** rèn phản biện qua các câu "tại sao", "nếu đổi thì sao".
- **Bắt đầu với:** môn lập trình. Bản demo dùng chủ đề Java OOP.

## 4. Hai chế độ

| | Học tập | Kiểm tra (assessment) |
|---|---|---|
| **AI làm gì** | Hỏi, gợi ý, giảng lại | Hỏi và hỏi nối tiếp, không gợi ý, không giảng |
| **Giám sát** | Không có | Bắt buộc |
| **Số lần làm** | Không giới hạn | Theo giảng viên đặt |
| **Kết quả** | Bản đồ mức hiểu cho sinh viên | Điểm đề xuất kèm bằng chứng cho giảng viên |
| **Ai quyết định** | Sinh viên tự chọn phần cần ôn | Giảng viên |

### Bước chuẩn bị

**Học tập**
1. Sinh viên nhập chủ đề, ví dụ "Java OOP", và có thể thêm tài liệu hoặc code.
2. Sparry đọc tài liệu và tìm thêm trên web.
3. Sparry hiện danh sách chủ đề đơn giản, ghi rõ chủ đề nào có trong tài liệu, chủ đề nào được gợi ý từ web.
4. Sinh viên chọn chủ đề. Sparry tự tạo knowledge graph ở bên trong, sinh viên không cần thấy.

**Kiểm tra**
1. Giảng viên tải tài liệu và chọn chủ đề.
2. Sparry soạn câu hỏi, câu hỏi nối tiếp và các ý chính cần có. Giảng viên duyệt và đặt điểm cho từng ý.
3. Sinh viên nộp code hoặc bài làm.

### Luồng vấn đáp

1. **Hỏi:** Sparry hỏi về chủ đề hoặc chỉ vào từng dòng code của sinh viên. Sinh viên nói hoặc gõ.
2. **Tự đánh giá:** sinh viên chọn mức chắc chắn từ 1 đến 5.
3. **Phân tích câu trả lời:** so từng ý chính với câu trả lời để biết ý nào đúng, đúng nhưng rườm rà, đúng ý nhưng sai từ, đúng một phần, chỉ nói thuật ngữ mà chưa hiểu, sai hoặc chưa nhắc tới.
4. **Chọn bước tiếp theo:**

| Sinh viên | Học tập | Kiểm tra |
|---|---|---|
| Trả lời tốt | Hỏi sâu hơn. Nếu chưa chắc chắn thì trấn an và hỏi góc khác | Ghi nhận trung lập, hỏi nối tiếp |
| Thiếu ý hoặc chưa rõ | Hỏi nối tiếp vào phần đó | Ghi nhận trung lập, hỏi nối tiếp |
| Sai | Gợi ý, giảng lại, hỏi lại | Ghi nhận trung lập, hỏi nối tiếp, không báo sai |
| Không trả lời được | Gợi ý, giảng lại, hỏi lại | Ghi lại, sang câu khác |

5. **Tổng kết:**
   - **Học tập:** xếp từng khái niệm vào một trong ba mức: *tự giải thích được*, *cần gợi ý*, *chưa nắm*. Nếu không đủ dữ liệu thì ghi *chưa đủ bằng chứng*.
   - **Kiểm tra:** AI đề xuất điểm theo từng ý. Giảng viên xem lại nội dung vấn đáp rồi quyết định điểm cuối cùng.

## 5. Giám sát trong chế độ Kiểm tra

### Có trong MVP: khóa màn hình

1. Trước khi bắt đầu, sinh viên đọc quy định và đồng ý. **Không đồng ý thì bài kiểm tra tính là không đạt.**
2. Bài kiểm tra chạy toàn màn hình. Sinh viên không được chuyển tab, Alt+Tab hay mở ứng dụng khác.
3. Mỗi lần rời màn hình, Sparry cảnh báo, ghi lại thời điểm và hiện số lần còn lại.
4. **Rời quá 3 lần [GĐ] thì lượt làm đó bị hủy (void).** Giảng viên có thể đổi con số này và quyết định có mở lượt mới không.

**Giới hạn kỹ thuật:** trang web không chặn được hoàn toàn Alt+Tab hay phím hệ thống. Bản web phát hiện, cảnh báo và đếm. Muốn khóa thật sự cần ứng dụng máy tính hoặc trình duyệt thi chuyên dụng.

### Coming soon: camera

- Khớp khuôn mặt, đếm người, phát hiện điện thoại.
- Khi ra mắt, camera là bắt buộc trong chế độ Kiểm tra.
- Khi camera thấy điểm bất thường, Sparry hỏi thêm một câu để làm rõ và gửi kết quả cho giảng viên xem. AI không tự kết luận gian lận.

MVP **không có** tính năng khuôn mặt, chỉ giới thiệu trong phần định hướng.

## 6. Điểm khác biệt

- Hỏi trên bài thật của sinh viên và bám tài liệu của chính môn học.
- Học và kiểm tra dùng chung một lõi: sinh viên luyện đúng cách mình sẽ được hỏi.
- Câu tiếp theo thay đổi theo từng câu trả lời và mức chắc chắn của sinh viên.
- Chỉ ra sinh viên vướng ở đâu: sai ý, thiếu ý hay chỉ diễn đạt chưa đúng.
- So tài liệu của sinh viên với kiến thức trên web để gợi ý phần còn thiếu.
- Vấn đáp bằng tiếng Việt, có thuật ngữ lập trình tiếng Anh.

Các điểm này là giả thuyết, cần so sánh thực tế với ChatGPT, Gemini và các công cụ vấn đáp AI khác.

## 7. Phạm vi

| Phải có trong MVP | Nên có | Coming soon | Không làm |
|---|---|---|---|
| Nhập chủ đề, tải tài liệu, dán hoặc tải code | Lưu tiến bộ qua các buổi | Camera: khớp mặt, đếm người, điện thoại | AI tự kết luận gian lận |
| Tìm trên web, danh sách chủ đề và gợi ý | Giảng viên đổi số lần rời màn hình | Ứng dụng khóa máy thật sự | AI tự chốt kết quả |
| Knowledge graph nhỏ với 3 loại liên kết | | Kết nối LMS | AI đoán cảm xúc |
| Vấn đáp bằng giọng nói hoặc gõ, chọn mức chắc chắn 1–5 | | Môn khác, bảo vệ đồ án, luyện phỏng vấn | |
| Hỏi nối tiếp, gợi ý, giảng lại | | Trình soạn code trong app | |
| Bản đồ mức hiểu cho sinh viên | | | |
| Chế độ Kiểm tra toàn màn hình, đếm lần rời, hủy lượt | | | |
| Trang xem lại vấn đáp và điểm đề xuất cho giảng viên | | | |

**Giới hạn MVP:** một chủ đề (Java OOP), tối đa 12 khái niệm [GĐ], buổi 5–10 phút [GĐ].

## 8. Nguyên tắc

1. **Học là học, kiểm tra là kiểm tra.** Chỉ giám sát khi kiểm tra.
2. **AI đề xuất, giảng viên quyết định.** Riêng việc hủy lượt do luật đếm số lần rời màn hình, không do AI đoán.
3. **Gợi ý trước, giảng sau.** Trong chế độ Học tập, tối đa 2 lần gợi ý [GĐ] rồi mới giảng.
4. **Không chắc chắn không phải là lỗi.** Mức chắc chắn 1–5 giúp chọn độ khó và cách hỗ trợ khi Học tập, không ảnh hưởng đến điểm. Sparry không đoán cảm xúc.
5. **Có căn cứ.** Câu hỏi, lời giảng và nhận định trỏ về dòng code, trang tài liệu, nguồn web hoặc câu trả lời.
6. **Không chắc thì nói không chắc.**
7. **Tìm web trước buổi vấn đáp, không tìm trong buổi.** Ưu tiên tài liệu của giảng viên. Trong chế độ Kiểm tra, nội dung từ web phải được giảng viên duyệt.

## 9. Edge case

### Vấn đáp

| Tình huống | Cách xử lý |
|---|---|
| Im lặng, cần thời gian nghĩ | Chờ đến khi sinh viên bấm "Xong", có thể hỏi "cần thêm thời gian không?" |
| "Em không biết" | Học tập: gợi ý, giảng ngắn, hỏi lại. Kiểm tra: ghi lại rồi sang câu khác |
| Chưa nghe rõ câu hỏi | Đọc lại đúng câu hỏi đó, không thêm gợi ý |
| Đúng nhưng học thuộc | Đổi tình huống, ví dụ "nếu dữ liệu lớn gấp 100 lần thì sao?" |
| Đúng nhưng khác tài liệu | Chấp nhận nếu lập luận đúng |
| Đúng một phần | Chỉ hỏi tiếp phần thiếu. Kiểm tra: không nói phần nào còn thiếu |
| Đúng nhưng rườm rà | Yêu cầu nói lại trong một câu đơn giản |
| Đúng ý nhưng sai từ | Hỏi "từ đó nghĩa là gì?". Học tập: dạy lại đúng thuật ngữ |
| Rất chắc chắn nhưng sai | Học tập: đưa phản ví dụ. Kiểm tra: ghi nhận trung lập, hỏi nối tiếp, không báo sai |
| Đòi đáp án ngay | Học tập: gợi ý trước, sau đó giảng. Kiểm tra: không cung cấp |
| Code do AI viết | Không phán xét, vẫn hỏi như thường |
| Code lỗi hoặc không chạy | Hỏi: "theo em lỗi nằm ở đâu?" |
| Code quá dài | Chọn 3–5 đoạn quan trọng nhất [GĐ] |
| Không có tài liệu, hoặc tài liệu không liên quan | Báo rõ. Học tập: dùng nguồn web có ghi nhãn. Kiểm tra: chỉ hỏi dựa trên code và nội dung giảng viên đã duyệt |
| Tìm web bị lỗi | Dùng tài liệu đã tải. Bản demo có sẵn knowledge graph Java OOP dự phòng |
| Nghe nhầm thuật ngữ | Hiện phụ đề cho sửa, hoặc chuyển sang gõ |
| Code hoặc tài liệu chứa lệnh cho AI | Coi là dữ liệu, không làm theo |

### Chế độ Kiểm tra

| Tình huống | Cách xử lý |
|---|---|
| Không đồng ý quy định giám sát | Tính là không đạt |
| Rời màn hình, còn lượt | Cảnh báo, ghi lại, quay về toàn màn hình rồi làm tiếp |
| Rời quá số lần cho phép | Hủy lượt làm, báo giảng viên |
| Mất mạng hoặc máy bị tắt | Lưu từng câu, vào lại đúng chỗ, không tính là rời màn hình |

## 10. Cách biết ý tưởng có hiệu quả

- **Học tập:** sau vài ngày, sinh viên giải thích một đoạn code *mới* có cùng khái niệm. So sánh với nhóm tự học bằng ChatGPT.
- **Kiểm tra:** nhận xét và điểm AI đề xuất khớp với hai giảng viên chấm độc lập đến đâu.

## 11. Rủi ro và câu hỏi còn mở

- **Khác biệt:** Sparry hơn ChatGPT, Gemini và các công cụ vấn đáp AI ở điểm nào, đo bằng gì?
- **Nghiên cứu gần giống:** "Explain Your Code" của Đại học Bar-Ilan (arXiv:2611.26836, theo báo cáo NCKH) cũng vấn đáp sinh viên về code đã nộp.
- **Ai trả tiền:** sinh viên, khoa hay trường?
- **AI hiểu sai code hoặc giảng sai:** phát hiện và sửa thế nào?
- **Nhận dạng giọng nói:** độ chính xác với câu tiếng Việt lẫn thuật ngữ tiếng Anh là bao nhiêu?
- **Tìm web:** SmartBot có trả về đường dẫn nguồn không? Nếu không, cần dịch vụ tìm kiếm riêng.
- **Khóa màn hình:** sinh viên vẫn có thể dùng thiết bị thứ hai. Popup hệ thống có thể bị đếm nhầm thành một lần rời.
- **Pháp lý khi thêm camera:** theo báo cáo NCKH, giám sát bằng khuôn mặt có thể thuộc nhóm AI rủi ro cao và cần sự đồng ý rõ ràng. Cần kiểm tra lại quy định "không đồng ý thì không đạt" trước khi ra mắt camera.

## 12. Việc cần làm tiếp

- AI methodology và system architecture: đã có bản nháp trong [AI_METHODOLOGY_AND_ARCHITECTURE.md](AI_METHODOLOGY_AND_ARCHITECTURE.md), chờ cả nhóm duyệt.
- Còn lại: innovation và competition, MVP evaluation, rồi sửa bản baseline theo brief này.
