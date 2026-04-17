
from flask import Flask, render_template, request, jsonify
import re
# Import thư viện xử lý tiếng Việt underthesea
from underthesea import word_tokenize

# Khởi tạo ứng dụng Flask
app = Flask(__name__)

# BƯỚC C và D: Tận dụng kiểu Cấu trúc dữ liệu "Dictionary" (Kho từ điển) có sẵn của Python
# Cấu trúc của dict python ánh xạ chuẩn xác key-value để làm kho từ điển, tốc độ tra cứu O(1) rất nhanh.
ABBREVIATIONS = {
    "ko": "không",
    "dc": "được",
    "vs": "với",
    "ok": "đồng ý",
    "ntn": "như thế nào",
    "mk": "mình",
    "toi": "tôi",
    "hc": "học",
    "bt": "biết",
    "cx": "cũng",
    "v": "vậy",
    "z": "vậy",
    "dị": "vậy",
    "ts": "thì sao",
    "tt": "tương tác",
    "vt": "vậy thôi",
    "j": "gì",
    "iu": "yêu",
    "iu em": "yêu em",
    "iu anh": "yêu anh",
    "iu mk": "yêu mk",
    "iu bn": "yêu bạn",
    "iu mn": "yêu mọi người",
    
    
    
}

DIACRITICS_DICT = {
    "rat": "rất",
    "vui": "vui",
    "vi": "vì",
    "phai": "phải",
    "di": "đi",
    "lam": "làm",
    "hom": "hôm",
    "nay": "nay",
    "chinh": "chính",
    "ta": "tả",
    "chuan": "chuẩn",
    "hoa": "hóa",
    "khong": "không",
    "hoc": "học",
    "biet": "biết",
    "sua": "sửa"
}

# PHÙ HỢP - PHONG PHU: Bộ từ điển cụm từ
PHRASES_DICT = {
    # Nhóm chữ A
    "an toan": "an toàn",
    "an tam": "an tâm",
    "an ninh": "an ninh",
    "an ui": "an ủi",
    "an yen": "an yên",
    "an lac": "an lạc",
    "an hoc": "ăn học",
    "an hoc tap": "ăn học tập",
    "an phan": "an phận",
    "anh em": "anh em",
    "anh sang": "ánh sáng",
    "anh huong": "ảnh hưởng",
    "anh dang": "ánh dương",
    "anh tai": "anh tài",
    "ao uoc": "ao ước",
    "ao them": "ảo ảnh",
    "am ap": "ấm áp",
    "am chong": "ấm cúng",
    "am thuc": "ẩm thực",
    "am thanh": "âm thanh",
    "ap dao": "áp đảo",
    "ap luc": "áp lực",
    "ap dung": "áp dụng",
    "ap phich": "áp phích",
    "ap uat": "áp uất",
    "ap ung": "ấp úng",
    "ac liet": "ác liệt",
    "an chay": "ăn chay",
    "an kien": "ăn kiêng",
    "an hoan": "hân hoan",
    "ap suat": "áp suất",
    "an com chua": "ăn cơm chưa",
    "anh dang lam gi": "anh đang làm gì",
    "anh co di khong": "anh có đi không",
    "ai dang goi toi": "ai đang gọi tôi",
    "ai biet chuyen nay": "ai biết chuyện này",
    "an xong roi ha": "ăn xong rồi hả",
    "anh oi em yeu anh": "anh ơi em yêu anh",
    "an noi cho can than vao nha": "ăn nói cho cẩn thận vào nha",
    "anh em minh di choi di": "anh em mình đi chơi đi",
    
    # Nhóm chữ B
    "bao gio": "bao giờ",
    "bao nhieu": "bao nhiêu",
    "bao gom": "bao gồm",
    "bao ve": "bảo vệ",
    "bao cao": "báo cáo",
    "bao hanh": "bảo hành",
    "bao ton": "bảo tồn",
    "binh thuong": "bình thường",
    "binh an": "bình an",
    "binh tinh": "bình tĩnh",
    "binh dang": "bình đẳng",
    "bat dau": "bắt đầu",
    "bat buoc": "bắt buộc",
    "bat ngo": "bất ngờ",
    "bat ky": "bất kỳ",
    "bat loi": "bất lợi",
    "ban be": "bạn bè",
    "ban than": "bản thân",
    "ban chat": "bản chất",
    "ban hang": "bán hàng",
    "ban phim": "bàn phím",
    "bai hoc": "bài học",
    "bai tap": "bài tập",
    "bai viet": "bài viết",
    "bo sung": "bổ sung",
    "bo qua": "bỏ qua",
    "bo tri": "bố trí",
    "bo phan": "bộ phận",
    "ben canh": "bên cạnh",
    "ben trong": "bên trong",
    "ben ngoai": "bên ngoài",
    "buoi sang": "buổi sáng",
    "buoi toi": "buổi tối",
    "buoi chieu": "buổi chiều",
    "ban oi an com chua": "bạn ơi ăn cơm chưa",
    "ban co khoe khong": "bạn có khỏe không",
    "ban co muon di choi khong": "bạn có muốn đi chơi không",
    "ban co muon an com khong": "bạn có muốn ăn cơm không",
    "bit j ko ma": "biết gì không má",
    "bai tap hom qua nop chua": "bài tập hôm qua nộp chưa",
   
    
    
    # Nhóm chữ C
    "cam on ban": "cảm ơn bạn",
    "chao buoi sang": "chào buổi sáng",
    "chao buoi chieu": "chào buổi chiều",
    "chao buoi toi": "chào buổi tối",
    "chuc mung sinh nhat": "chúc mừng sinh nhật",
    "chuc mung nam moi": "chúc mừng năm mới",
    "chuc ngu ngon": "chúc ngủ ngon",
    "con yeu me": "con yêu mẹ",
    "con yeu ba": "con yêu ba",
    "con nho nha": "con nhớ nhà",
    "co gang len": "cố gắng lên",
    "canh dep qua": "cảnh đẹp quá",
    "chuyen gi vay": "chuyện gì vậy",
    "cau noi nay": "câu nói này",
    "cau chuyen hay": "câu chuyện hay",
    "cuoi len nao": "cười lên nào",
    "cung di thoi": "cùng đi thôi",
    "cho toi biet": "cho tôi biết",
    "cho em hoi": "cho em hỏi",
    "cam thay vui": "cảm thấy vui",
    "cam thay buon": "cảm thấy buồn",
    "cam thay met": "cảm thấy mệt",
    "can than nhe": "cẩn thận nhé",
    "con nua khong": "còn nữa không",
    "co chac khong": "có chắc không",
    "co tin khong": "có tin không",
    "co hieu khong": "có hiểu không",
    "co ranh khong": "có rảnh không",
    "co sao khong": "có sao không",
    "co chuyen gi": "có chuyện gì",
    "cuoc doi nay": "cuộc đời này",
    "cuoc choi nay": "cuộc chơi này",
    "cong viec tot": "công việc tốt",
    "cong viec ban": "công việc bận",
    "con duong dai": "con đường dài",
    "con duong vang": "con đường vắng",
    "con mua rao": "cơn mưa rào",
    "con gio mat": "cơn gió mát",
    "con song vang": "con sóng vắng",
    "con meo nho": "con mèo nhỏ",
    "con cho con": "con chó con",
    "con ga gay": "con gà gáy",
    "con chim hot": "con chim hót",
    "con ca boi": "con cá bơi",
    "canh buom xinh": "cánh buồm xinh",
    "canh dong lua": "cánh đồng lúa",
    "canh quan dep": "cảnh quan đẹp",
    "canh bao truoc": "cảnh báo trước",
    "canh giac nhe": "cảnh giác nhé",
    "chung minh yeu nhau": "chúng mình yêu nhau",
    # Nhóm chữ D
    "dang lam gi": "đang làm gì",
    "di dau vay": "đi đâu vậy",
    "dang o dau": "đang ở đâu",
    "dung lo lang": "đừng lo lắng",
    "dung ngai nhe": "đừng ngại nhé",
    "dung buon nhe": "đừng buồn nhé",
    "de thuong qua": "dễ thương quá",
    "dep trai qua": "đẹp trai quá",
    "dep gai qua": "đẹp gái quá",
    "di choi thoi": "đi chơi thôi",
    "di an com": "đi ăn cơm",
    "di ngu thoi": "đi ngủ thôi",
    "dung lai di": "dừng lại đi",
    "dung vay dung vay": "đúng vậy đúng vậy",
    "dung co noi": "đừng có nói",
    "dung lam vay": "đừng làm vậy",
    "dang nghi gi": "đang nghĩ gì",
    "dang doi ai": "đang đợi ai",
    "dang xem phim": "đang xem phim",
    "dang nghe nhac": "đang nghe nhạc",
    "dang hoc bai": "đang học bài",
    "dang tam mat": "đang tắm mát",
    "dang ban nhe": "đang bận nhé",
    "dang ngu nhe": "đang ngủ nhé",
    "dang an nhe": "đang ăn nhé",
    "den noi chua": "đến nơi chưa",
    "da lau roi": "đã lâu rồi",
    "da xong chua": "đã xong chưa",
    "da hieu chua": "đã hiểu chưa",
    "da tin chua": "đã tin chưa",
    "da thay chua": "đã thấy chưa",
    "da biet chua": "đã biết chưa",
    "duoc roi nhe": "được rồi nhé",
    "duoc chu duoc chu": "được chứ được chứ",
    "dung roi dung roi": "đúng rồi đúng rồi",
    "dung mot minh": "đứng một mình",
    "doi chot ti": "đợi chút tí",
    "doi em nhe": "đợi em nhé",
    "doi anh nhe": "đợi anh nhé",
    "di du lich": "đi du lịch",
    "di cong tac": "đi công tác",
    "di lam thoi": "đi làm thôi",
    "di hoc thoi": "đi học thôi",
    "du le hoi": "dự lễ hội",
    "du dam cuoi": "dự đám cưới",
    "du sinh nhat": "dự sinh nhật",
    "day som nhe": "dậy sớm nhé",
    "day thoi nao": "dậy thôi nào",
    "dem nay dep": "đêm nay đẹp",
    "dieu do tot": "điều đó tốt",
    # Cụm từ đặc biệt
    "ahhh iu emmm": "anh yêu em",
    "mk ko biet bn di dau ma ko rep tn": "mình không biết bạn đi đâu mà không trả lời tin nhắn",
    "may biet cai gi ma noi": "mày biết cái gì mà nói",
   
    

}   

# --- ROUTE TRANG CHỦ ---
@app.route('/')
def index():
    # Hiển thị giao diện chính từ file templates/index.html
    return render_template('index.html')

# --- ROUTE XỬ LÝ CHÍNH (API) ---
@app.route('/process', methods=['POST'])
def process():
    # Nhận dữ liệu JSON gửi lên từ trình duyệt (JavaScript)
    data = request.get_json()
    raw_text = data.get('text', '') # Lấy văn bản thô từ field 'text'
    
    # Kiểm tra giới hạn số lượng từ để đảm bảo hiệu năng
    words_count = len(raw_text.split())
    if words_count > 50:
        return jsonify({"error": "Văn bản vượt quá giới hạn 50 từ."}), 400

    # Khởi tạo danh sách 'logs' để ghi lại quá trình xử lý từng bước (hiển thị trên giao diện)
    logs = [] 
    logs.append(f"Input ban đầu: '{raw_text}'")

    # ----- BƯỚC A: Tách từ (Tokenization) -----
    # Sử dụng thư viện underthesea để nhận diện các từ ghép trong tiếng Việt
    logs.append("----- BƯỚC A: Tách từ bằng underthesea -----")
    tokens = word_tokenize(raw_text) 
    logs.append(f"[A] Kết quả Tokenization: {tokens}")
    step_a_text = " | ".join(tokens)

    # ----- BƯỚC B: Sửa lỗi theo cụm từ (Phrase Matching) -----
    # Ưu tiên xử lý các cụm từ dài trước (Teen Code hoặc từ không dấu)
    logs.append("----- BƯỚC B: Sửa lỗi theo cụm từ (Phrase Matching) -----")
    temp_text = raw_text
    # Sắp xếp từ điển cụm từ theo độ dài giảm dần để khớp các cụm dài nhất có thể
    sorted_phrases = sorted(PHRASES_DICT.keys(), key=len, reverse=True)
    for phrase in sorted_phrases:
        correction = PHRASES_DICT[phrase]
        # Sử dụng Regex để tìm từ chính xác (không bị dính vào các từ khác)
        pattern = re.compile(r'\b' + re.escape(phrase) + r'\b', re.IGNORECASE)
        if pattern.search(temp_text):
            temp_text = pattern.sub(correction, temp_text)
            logs.append(f"[B] Khớp cụm từ: '{phrase}' -> '{correction}'")
    step_b_text = temp_text

    # ----- BƯỚC C: Loại bỏ từ lặp và ký tự lặp -----
    # Xử lý cả lặp từ (ví dụ: "vui vui" -> "vui") và lặp ký tự (ví dụ: "vuii" -> "vui")
    logs.append("----- BƯỚC C: Loại bỏ từ lặp và ký tự lặp -----")
    
    # 1. Loại bỏ các từ lặp lại liên tiếp
    raw_words_b = step_b_text.split()
    unique_words_c = []
    if raw_words_b:
        unique_words_c.append(raw_words_b[0])
        for i in range(1, len(raw_words_b)):
            # So sánh từ hiện tại với từ ngay trước đó (không phân biệt hoa thường)
            if raw_words_b[i].lower() != raw_words_b[i-1].lower():
                unique_words_c.append(raw_words_b[i])
            else:
                logs.append(f"[C] Loại bỏ từ lặp: '{raw_words_b[i]}'")

    # 2. Loại bỏ các ký tự lặp lại trong từng từ (Teen code)
    step_c_words = []
    for w in unique_words_c:
        # Regex tìm các ký tự lặp từ 2 lần trở lên (thay {2,} bằng +)
        cleaned_word = re.sub(r'(.)\1+', r'\1', w)
        step_c_words.append(cleaned_word)
        if cleaned_word != w:
            logs.append(f"[C] Lọc ký tự lặp: '{w}' -> '{cleaned_word}'")
            
    step_c_text = " ".join(step_c_words)

    # ----- BƯỚC D: Sửa lỗi viết tắt (Abbreviations) -----
    # Tra cứu trong từ điển ABBREVIATIONS (ko -> không, dc -> được,...)
    logs.append("----- BƯỚC D: Sửa lỗi viết tắt -----")
    step_d_words = []
    for w in step_c_words:
        lower_w = w.lower() 
        if lower_w in ABBREVIATIONS:
            full_word = ABBREVIATIONS[lower_w]
            step_d_words.append(full_word)
            logs.append(f"[D] Thay thế viết tắt: '{w}' -> '{full_word}'")
        else:
            step_d_words.append(w)
    step_d_text = " ".join(step_d_words)

    # ----- BƯỚC E: Thêm dấu cho từ đơn lẻ (Single Word Diacritics) -----
    # Xử lý các từ không dấu đơn lẻ còn sót lại
    logs.append("----- BƯỚC E: Thêm dấu đơn lẻ còn sót lại -----")
    words_e = step_d_text.split()
    step_e_words = []
    for w in words_e:
        lower_w = w.lower()
        if lower_w in DIACRITICS_DICT:
            correct_word = DIACRITICS_DICT[lower_w]
            step_e_words.append(correct_word)
            if correct_word != lower_w:
                logs.append(f"[E] Thêm dấu đơn: '{w}' -> '{correct_word}'")
        else:
            step_e_words.append(w)
    step_e_text = " ".join(step_e_words)

    # Kết quả cuối cùng sau 5 bước xử lý
    final_text = step_e_text
    logs.append(f"Kết quả cuối cùng thu được: '{final_text}'")

    # Trả về kết quả dưới dạng JSON cho Frontend hiển thị
    return jsonify({
        "success": True,
        "logs": logs,     # Danh sách vết xử lý
        "steps": {        # Kết quả tạm thời của từng bước
            "A": step_a_text,
            "B": step_b_text,
            "C": step_c_text,
            "D": step_d_text,
            "E": step_e_text
        },
        "result": final_text # Kết quả chuẩn hóa cuối cùng
    })

# --- KHỞI CHẠY ỨNG DỤNG ---
if __name__ == '__main__':
    # Chạy Flask ở chế độ debug để tự động tải lại khi có thay đổi code
    app.run(debug=True)
