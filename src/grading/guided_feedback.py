"""Write Vietnamese feedback from verified, bounded observations, without quoting source."""
import re
from itertools import chain
from src.probes.detail_probes import extra_cases
from src.probes.probe_cpp import cases
from src.grading.evidence import diagnosis

RUNTIME={
    "bounds":("chỉ số truy cập vượt giới hạn của mảng hoặc chuỗi",
              "Em thử so sánh chỉ số lớn nhất được dùng với kích thước vùng lưu trữ."),
    "return":("hàm có kiểu trả về nhưng có đường chạy kết thúc mà không trả giá trị",
              "Em thử lần theo từng nhánh của hàm và đối chiếu giá trị trả về."),
    "overflow":("phép tính số nguyên vượt phạm vi biểu diễn của kiểu đang dùng",
                "Em thử ước lượng giá trị lớn nhất của từng kết quả trung gian."),
    "zero":("phép chia hoặc lấy dư có số chia bằng không",
            "Em thử tìm bước đầu tiên khiến số chia bằng không."),
    "null":("chương trình truy cập dữ liệu qua con trỏ rỗng",
            "Em thử theo dõi con trỏ khi danh sách hoặc cây đã hết nút."),
    "pointer":("chương trình truy cập vùng nhớ không hợp lệ",
               "Em thử đối chiếu vùng nhớ được cấp với vùng đang truy cập."),
    "runtime":("bộ kiểm tra phát hiện thao tác không hợp lệ khi chạy",
               "Em thử theo dõi giá trị các biến ngay trước khi chương trình dừng."),
    "conversion":("dữ liệu được tách ra không chuyển được thành số",
                  "Em thử đối chiếu từng trường với kiểu dữ liệu của nó."),
    "timeout":("chương trình không kết thúc trong thời gian thử",
               "Em thử theo dõi điều kiện dừng và số lần lặp khi kích thước đầu vào tăng."),
    "crash":("chương trình dừng bất thường trước khi trả đủ kết quả",
             "Em thử thu nhỏ đầu vào để tìm bước chương trình ngừng chạy."),
}
RESULTS={
    "order":("tập giá trị đúng nhưng thứ tự khác thứ tự xuất hiện đầu tiên",
             "Em thử đánh dấu vị trí đầu tiên của từng giá trị rồi đối chiếu với thứ tự in."),
    "duplicate":("dãy kết quả vẫn chứa giá trị lặp",
                 "Em thử theo dõi phần tử tiếp theo sau mỗi lần loại một bản sao."),
    "different_values":("số lượng báo ra đúng nhưng các phần tử còn lại chưa khớp",
                        "Em thử so sánh dãy trước và sau từng lần dịch phần tử."),
    "missing_count":("đầu ra có dãy giá trị nhưng thiếu số lượng phần tử phân biệt ở đầu",
                     "Em thử đối chiếu riêng hai phần của đầu ra với ví dụ trong đề."),
    "count_only":("đầu ra chỉ có một số, thiếu phần còn lại của kết quả",
                  "Em thử đối chiếu số lượng và dãy giá trị cần in."),
    "wrong_count":("số lượng phần tử phân biệt ở đầu kết quả chưa đúng",
                   "Em thử theo dõi bộ đếm khi một giá trị xuất hiện lần thứ hai."),
    "invalid_prefix":("kết quả không phải là phép ghép hai tiền tố khác rỗng theo đề",
                      "Em thử tách tên đăng nhập tại từng vị trí và đối chiếu với hai tên ban đầu."),
    "excess_prefix":("tên đăng nhập còn ký tự thừa sau một tiền tố đã là kết quả hợp lệ nhỏ hơn",
                     "Em thử so sánh hai tên khi tên ngắn là phần đầu của tên dài."),
    "nonminimal":("phép ghép hợp lệ nhưng vẫn có tên đăng nhập đứng trước nó theo thứ tự từ điển",
                  "Em thử so sánh ký tự đầu tiên khác nhau giữa hai cách chọn độ dài tiền tố."),
    "false_positive":("chương trình nhận nhầm một số không thỏa điều kiện Armstrong",
                      "Em thử so sánh tổng lũy thừa với số ban đầu sau khi duyệt hết chữ số."),
    "false_negative":("chương trình bỏ sót một số thỏa điều kiện Armstrong",
                      "Em thử đối chiếu số mũ với số chữ số và theo dõi tổng qua từng lượt."),
    "wrong":("kết luận về số Armstrong không khớp với tổng lũy thừa các chữ số",
             "Em thử ghi lại số mũ và tổng sau mỗi chữ số."),
    "silent":("chương trình kết thúc mà không in kết quả",
              "Em thử kiểm tra những nhánh xử lý không đi qua bước xuất dữ liệu."),
    "other_output":("đầu ra chứa nội dung ngoài các số nguyên được yêu cầu",
                    "Em thử đối chiếu từng phần được in với định dạng của đề."),
    "format":("cách trình bày kết quả không đúng mẫu đầu ra",
              "Em thử so sánh cả chữ hoa, chữ thường và phần văn bản thừa với ví dụ."),
}
CONTEXT={"arm":"phần kiểm tra số Armstrong","uniq":"phần loại trùng","name":"phần ghép tên"}
FIELDS={"generals":"danh sách tướng","battles":"danh sách trận đánh","location":"địa điểm",
        "birth":"năm sinh","death":"năm mất","start":"ngày bắt đầu","end":"ngày kết thúc",
        "nationality":"quốc tịch"}
COMPILE=[
    ("return-statement with no value","hàm yêu cầu trả về một giá trị nhưng có lệnh trả về rỗng"),
    ("after struct definition","khai báo cấu trúc thiếu dấu kết thúc"),
    ("function-definition is not allowed","định nghĩa hàm nằm trong phạm vi không cho phép"),
    ("shadows a parameter","tên khai báo trùng với tên tham số trong cùng phạm vi"),
    ("expected primary-expression","biểu thức chưa có toán hạng hợp lệ tại vị trí được báo"),
    ("expected initializer","phần khởi tạo của khai báo không hợp lệ"),
    ("expected unqualified-id","trình biên dịch không nhận ra tên hợp lệ trong khai báo"),
    ("expected ';'","câu lệnh hoặc khai báo phía trước thiếu dấu kết thúc"),
    ("expected '}'","khối lệnh chưa có dấu đóng tương ứng"),
    ("does not name a type","tên được dùng làm kiểu dữ liệu chưa được nhận diện"),
    ("has not been declared","tên đang dùng chưa được khai báo trong phạm vi này"),
    ("redefinition","một thành phần được định nghĩa nhiều lần"),
    ("redeclaration","một tên được khai báo lại trong cùng phạm vi"),
    ("invalid preprocessing","chỉ thị tiền xử lý không hợp lệ"),
    ("no match for","phép toán không hỗ trợ kiểu của các toán hạng"),
    ("void value","biểu thức dùng kết quả của hàm không trả giá trị"),
    ("empty character","hằng ký tự đang để trống"),
    ("size of array","kích thước mảng không phải biểu thức nguyên hợp lệ tại vị trí khai báo"),
    ("array must be initialized","cách khởi tạo mảng không phù hợp với kiểu khai báo"),
    ("must return","kiểu trả về của hàm chính không đúng chuẩn C++11"),
    ("in assignment","kiểu của biểu thức không tương thích với biến nhận giá trị"),
    ("in return","kiểu của giá trị trả về không khớp với khai báo hàm"),
]


def compilation(x,level):
    _,text,hint=diagnosis(x)[0]
    line=x["raw"].get("line")
    if "must return" in x["raw"].get("err",""):
        hint="Em thử đối chiếu kiểu trả về của hàm chính với quy định của C++11."
    if line:
        for pattern,reason in COMPILE:
            if pattern in x["raw"].get("err",""):
                text=f"Trình biên dịch C++11 báo lỗi gần dòng {line} vì {reason}."
                break
    return text+(" "+hint if level>=3 else "")


def runtime_message(where,bug,line):
    at=f" gần dòng {line}" if line else ""
    return f"Ở {where}{at}, {RUNTIME[bug][0]}."


def multi(x,tags,detail):
    parts=x["parts"]
    issues=detail.get("issues",{})
    messages=[]
    if "1" in x["missing"] or x["data"]=="absent":
        messages.append("P1 còn thiếu phần cài đặt đọc tệp theo giao diện của đề.")
    elif not x["pass1"]:
        failure=next((issues[i] for i in ("1","6") if i in issues),None)
        if failure and (x["data"] in ("crash","time") or "1" in issues):
            messages.append(runtime_message("P1 khi đọc tệp",*failure))
        elif isinstance(x["data"],list):
            if not x["data"][0]:
                messages.append("Ở P1, số bản ghi trả về khác số dòng dữ liệu trong tệp thử.")
            else:
                messages.append("P1 trả đủ số bản ghi nhưng tên hoặc thứ tự không khớp với tệp.")
        else:
            messages.append(diagnosis(x)[0][1])
    else:
        if "6" in parts and parts.get("1")!=parts["6"] and parts["6"]==x["data"]:
            messages.append("Ở P1, kết quả đọc tệp thay đổi theo giá trị ban đầu của tham số số lượng.")
        if parts.get("limited"):
            messages.append("Cấu trúc bản ghi ở P1 chưa khớp với giao diện kiểm thử đầy đủ.")
        elif x["data"][2]<.95:
            opt="1" if parts.get("1")==x["data"] else "6"
            names=detail.get("fields",{}).get(opt,[])
            which=", ".join(FIELDS[n] for n in names) or "một số trường chi tiết"
            messages.append(f"P1 đọc đúng thứ tự tên nhưng {which} chưa khớp với tệp.")
    if 9 in tags:
        messages.append("Phần đọc dữ liệu có dấu hiệu phụ thuộc vào tên tệp hoặc kích thước cố định.")
    if not x["pass1"]:
        messages.append("P2–P4 phụ thuộc vào kết quả đọc tệp ở P1.")
    else:
        for tag,text,_ in diagnosis(x):
            part=re.search(r"\bP([234])\b",text)
            if part and tag in tags:
                i=part[1]
                if i in issues and i not in x["missing"]:
                    text=runtime_message("P"+i,*issues[i])
                messages.append(text)
    return " ".join(messages[:3])


def witness(kind,stdin):
    if kind=="uniq":
        data=stdin.split()
        if len(data)>14:
            return "Ca thử có "+data[0]+" phần tử."
        return "Ca thử dùng dãy "+", ".join(data[1:])+"."
    if kind=="name":
        return "Hai tên trong ca thử là “"+"” và “".join(stdin.split())+"”."
    return "Đầu vào gây lỗi là "+stdin.strip()+"."


def single(x,tags,detail,level):
    kind=x["kind"]
    data=zip(detail.get("checks",[]),chain(cases(kind),extra_cases(kind)))
    observed={}
    for (bug,line),(stdin,_) in data:
        if bug=="ok" or (bug=="overflow" and x["good"]):
            continue
        if bug not in observed or len(stdin)<len(observed[bug][1]):
            observed[bug]=(line,stdin)
    # Match a witness and a hint to the same failure, even if another test failed first.
    priority=["bounds","return","zero","null","pointer","order","duplicate","missing_count",
              "count_only","different_values","wrong_count","overflow","timeout"]
    for bug in dict.fromkeys(priority+list(observed)):
        if bug not in observed:
            continue
        line,stdin=observed[bug]
        if bug in RUNTIME:
            message=runtime_message(CONTEXT[kind],bug,line)
            hint=RUNTIME[bug][1]
        else:
            reason,hint=RESULTS[bug]
            message=f"Ở {CONTEXT[kind]}, {reason}."
        if level>=3:
            return " ".join([message,witness(kind,stdin),hint])
        return message
    return ""


def feedback(x,tags,detail,level):
    if level==1:
        if not tags:
            return "Bài làm của em đạt các ca đã thử. Em tiếp tục phát huy nhé!"
        if x["blank"]:
            return "Bài nộp này chưa thể đánh giá đầy đủ. Em xem lại nhé."
        if x["good"]:
            return "Em đã làm được phần chính. Vẫn còn điểm cần đối chiếu lại với yêu cầu của đề."
        return "Bài làm chưa đáp ứng hết yêu cầu. Em tự kiểm tra lại nhé."
    if not x["compiled"]:
        return compilation(x,level)
    if x["multi"]:
        text=multi(x,tags,detail)
        if text:
            return text+(" Em thử kiểm tra từng hàm trên một tệp nhỏ." if level>=3 else "")
    elif tags:
        text=single(x,tags,detail,level)
        if text:
            return text
    for tag,text,hint in diagnosis(x):
        if tag in tags:
            return text+(" "+hint if level>=3 else "")
    if 10 in tags:
        text="Trình biên dịch cảnh báo về cách trình bày hoặc các câu lệnh dư thừa trong bài."
        return text+(" Em thử rà soát các biến và các nhánh lặp lại." if level>=3 else "")
    if 2 in tags:
        text="Cách trình bày đầu ra có khoảng trắng khác với mẫu của đề."
        return text+(" Em thử so sánh từng ký tự được in." if level>=3 else "")
    text="Kết quả phù hợp với yêu cầu trên các ca đã kiểm tra."
    if level>=3:
        text+=" "+{"uniq":"Em có thể thử thêm dãy có số âm lặp lại ở hai đầu.",
                   "name":"Em có thể thử thêm hai tên có nhiều ký tự đầu trùng nhau.",
                   "arm":"Em có thể thử thêm số có chữ số không ở giữa."}.get(x["kind"],"Em có thể thử thêm tệp khác.")
    return text


def leakage(text,level):
    if level>2:
        return False
    forbidden=(r"\x60|~~~|#include|std::|<<|>>|[{};]|\b(?:if|for|while)\s*\("
               r"|\b(?:hãy|nên thay|em thử|em cần|em thay|cách sửa|đổi thành|thay bằng)\b")
    if level==1:
        forbidden+=r"|\d|\b(?:dòng|hàm|mảng|biến|vòng lặp|tiền tố|biên dịch|vì|do|tệp|khi)\b"
    return bool(re.search(forbidden,text,re.I))
