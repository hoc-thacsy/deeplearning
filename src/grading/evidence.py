"""Convert sandbox observations into candidate scores, diagnoses and Vietnamese feedback."""
from collections import Counter
import re
from src.models.joint_llm import clean
from src.probes.probe_cpp import cases

DIMS=("compilable","io_format","logic","edge_case","complexity","code_quality")
MULTI={"tree","list","battle"}


def part_quality(value):
    if isinstance(value,list):
        return 4*value[1]+value[0]+value[2]
    return -1


def best_part(parts, *ids):
    return max((parts.get(i,"unknown") for i in ids if i in parts),key=part_quality,default="unknown")


def features(raw, probe, model):
    code=clean(raw)
    kind=probe["kind"]
    parts=probe.get("parts",{})
    data=best_part(parts,"1","6")
    small=best_part(parts,"5","7")
    tests=probe.get("tests",[])
    counts=Counter(tests)
    fraction=counts["ok"]/max(1,len(tests))
    includes=bool(re.search(r'\bpow\s*\(',code)) and kind=="arm"
    functional=bool(tests) and all(v in ("ok","format","case") for v in tests)
    passed=bool(isinstance(data,list) and data[0] and data[1]==1)
    blocked=kind in MULTI and not passed and data!="unknown"
    hard=bool(re.search(r'(?:\[\s*20\s*\]|\b(?:i|n|j|k|count|size)\s*(?:=|<|<=)\s*20\b|\.open\s*\(\s*"[^"]+\.csv"|(?:ifstream|fstream)\s+\w+\s*\(\s*"[^"]+\.csv")',code))
    if passed and isinstance(small,list) and small[0]==0:
        hard=True
    if kind not in MULTI:
        hard=(kind=="arm" and len(set(re.findall(r'\b(?:153|370|371|407|1634|8208|9474)\b',code)))>=3) or (
            kind=="name" and '"harry"' in code and '"tom"' in code)
    return dict(kind=kind,multi=kind in MULTI,compiled=probe["compile"],blank=not code,commented=not code and bool(raw.strip()),
                raw=probe,model=model,counts=counts,f=fraction,good=functional,pow=includes,hard=hard,
                blocked=blocked,pass1=passed,data=data,small=small,parts=parts,
                missing=[i for i in ("1","2","3","4") if not re.search(r"\bprob"+i+r"\s*\([^)]*\)\s*\{(?!\s*\})",code)],
                loop=bool(re.search(r"\b(?:for|while)\s*\(",code)),
                func=len(re.findall(r"\b(?:int|bool|void|long|string|double|float|char)\s+\w+\s*\([^;]*?\)\s*\{",code))>1,
                main=bool(re.search(r"\bmain\s*\(",code)),
                eff=not(kind=="uniq" and re.search(r"(?:for|while)\s*\([^)]*\)\s*\{?\s*(?:for|while)\s*\(",code)))


def multi_rubric(total):
    mapping=[[0]*6,[1,0,0,0,0,0],[1,1,0,0,0,0],[1,1,1,0,0,0],[1,1,1,0,0,1],
             [1,1,2,0,0,1],[1,1,1,1,1,1],[1,1,2,1,1,1],[1,1,3,1,1,1],
             [1,1,4,1,1,1],[1,1,4,2,1,1]]
    return mapping[total]


def score(x,arm):
    # The mandatory gate is shared by every action. An unknown observation is not a failed test.
    m=x["model"][:6]
    c=x["counts"]
    if x["blank"]:
        return [0]*6
    if not x["compiled"]:
        return [0,0,0,0,0,int(not x["multi"] and (arm!=2 or m[5]==1))]
    if x["blocked"]:
        return [1,0,0,0,0,0]
    if x["multi"]:
        parts=x["parts"]
        if not x["pass1"]:
            return [1,0,0,0,0,0] if '1' in x['missing'] else [1,0,min(2,m[2]),0,0,m[5]]
        earned=1
        for key,weight in (("2",4),("3",2),("4",3)):
            result=parts.get(key)
            if result=="ok":
                earned+=weight
            elif key not in x["missing"]:
                partial=[0.35,0.65,0.15,0.25+0.5*m[2]/4][arm]
                # An implementation that cannot return a result earns less than
                # one that returns a structured but incorrect answer.
                if result in ("crash","time"):
                    partial=min(partial,0.15)
                if result is None:
                    partial=min(partial,0.25)
                earned+=partial*weight
        total=max(1,min(10,int(earned+0.5)))
        if x['data'][2]<.95 or x['hard']:
            total=min(9,total)
        if any(i in parts and parts[i]!="ok" for i in ["2","3","4"]):
            total=min(total,9)
        return multi_rubric(total)
    if x["good"]:
        return [1,int(c["format"]+c["case"]==0),4 if not (x["pow"] or x["hard"]) else 2,
                2 if not x["hard"] else 1,int(bool(x["eff"]) and not x["pow"]),1]
    if arm==3:
        return [1,*m[1:]]
    f=x["f"]
    io=int(not (c["case"] or c["format"] or c["silent"] or (not f and (c["crash"] or c["time"]))))
    if arm==0:
        logic=round(f*4)
        edge=int(f>=.4)+int(f>.92)
    elif arm==1:
        logic=3 if f>=.8 else (2 if f>0 or c["time"] else 0)
        edge=int(f>.05 or c["time"]>0)
    else:
        logic=min(3,int(f*3+.5)+int(m[2]>=3 and f>.1))
        edge=int(f>.25 and m[3]>=1)
    if x['pow'] or x['hard']:
        logic=min(logic,2)
    return [1,io,logic,edge,int(x["eff"] and not x["pow"] and (not c["time"] or arm==1)),1]


def diagnosis(x):
    """Each entry is a label index (1-based), observation and optional Level 3 hint."""
    k=x["kind"]
    data=x["data"]
    obs=[]
    def add(label,detail,hint):
        obs.append((label,detail,hint))
    if x["blank"]:
        reason=("Mã trong bài nằm trong chú thích nên trình biên dịch không nhận được chương trình để chạy."
                if x["commented"] else "Tệp được nộp đang trống nên chưa có chương trình để chạy.")
        add(1,reason,"Em hãy kiểm tra lại nội dung tệp và thử biên dịch trước khi nộp.")
        return obs
    if not x["compiled"]:
        err=x["raw"]["err"]
        line=x["raw"].get("line")
        where=f" gần dòng {line}" if line else ""
        reason="có lỗi cú pháp hoặc khai báo chưa hợp lệ"
        hint="Em thử kiểm tra khai báo và các dấu phân cách quanh vị trí báo lỗi đầu tiên."
        if "not declared" in err or "does not name" in err:
            reason="có tên biến, hàm hoặc kiểu dữ liệu chưa được khai báo trong phạm vi sử dụng"
            hint="Em thử đối chiếu tên, phạm vi khai báo và thư viện cần dùng."
        if "return-statement" in err or "cannot convert" in err or "could not convert" in err:
            reason="giá trị trả về hoặc kiểu dữ liệu không khớp với khai báo"
            hint="Em thử so sánh từng nhánh trả về với kiểu của hàm."
        if "main' must return" in err:
            reason="kiểu trả về của hàm chính không đúng chuẩn C++11"
        if "No such file" in err:
            reason="trình biên dịch không tìm được tệp được khai báo trong chỉ thị thư viện"
        if "no matching function" in err:
            reason="lời gọi hàm không khớp với khai báo"
        if err=="link":
            reason="thiếu điểm bắt đầu chương trình" if not x["main"] else "các hàm chưa liên kết được thành chương trình hoàn chỉnh"
            hint="Em thử kiểm tra sự có mặt và chữ ký của các hàm cần thiết."
        add(1,"Khi biên dịch theo C++11"+where+", "+reason+".",hint)
        if re.search(r'return-statement|no matching function|invalid conversion|could not convert',err):
            add(6,"Phần định nghĩa hàm chưa nhất quán với cách sử dụng.","Em kiểm tra kiểu tham số và giá trị trả về.")
        if x["multi"] and x["hard"]:
            add(9,"Phần đọc dữ liệu còn phụ thuộc vào kích thước hoặc tên tệp cố định.","Em hãy kiểm tra khi dữ liệu đầu vào thay đổi.")
        if x["pow"]:
            add(8,"Bài dùng hàm tính lũy thừa có sẵn mà đề đã cấm.","Em thử tìm cách tính lũy thừa từ các phép toán cơ bản.")
        return obs
    if x["multi"]:
        if x["parts"].get("limited"):
            add(6,"Ở P1, cấu trúc bản ghi chưa khớp hoàn toàn với khai báo theo đề nên không thể kiểm tra đủ các trường.","Em thử đối chiếu tên và kiểu từng trường với khai báo được cung cấp.")
        if data=="unknown":
            add(6,"Bộ kiểm thử chưa gọi được P1 theo giao diện quy định nên chưa xác nhận được dữ liệu đầu ra.","Em thử đối chiếu khai báo hàm và kiểu dữ liệu trả về với đề.")
        if x["blocked"]:
            if data=="absent" or '1' in x["missing"]:
                add(6,"Hàm đọc tệp ở P1 còn thiếu hoặc chưa có phần xử lý theo chữ ký đề yêu cầu.","Em hãy đối chiếu chữ ký và dữ liệu cần trả về ở P1.")
            elif data=="time":
                add(4,"P1 chưa kết thúc khi đọc tệp thử trong thời gian cho phép.","Em thử theo dõi trạng thái luồng đọc ở lần lặp cuối.")
            elif data=="crash":
                add(3,"Khi kiểm tra kết quả đọc tệp ở P1, chương trình dừng bất thường trước khi xác nhận đủ bản ghi.","Em thử kiểm tra giới hạn vùng nhớ và dữ liệu trả về sau mỗi bản ghi.")
            else:
                add(3,"P1 chưa trả về đủ các bản ghi đúng thứ tự của tệp, nên chưa thể tính điểm các câu phụ thuộc.","Em hãy đối chiếu số dòng dữ liệu và các trường đọc được với tệp gốc.")
            if x["hard"]:
                add(9,"Phần đọc còn có giả định cố định về tệp hoặc số phần tử.","Em thử thay đổi tên hoặc số dòng của tệp thử.")
            elif isinstance(data,list):
                add(2,"Dữ liệu thu được sau khi đọc chưa khớp với tệp đầu vào.","Em kiểm tra dấu phân cách giữa các trường.")
            return obs
        if x["hard"]:
            add(9,"Phần đọc dữ liệu có dấu hiệu phụ thuộc vào kích thước hoặc tên tệp cố định.","Em thử thay đổi số dòng và tên tệp đầu vào.")
        if isinstance(data,list) and data[2]<.95 and not x["parts"].get("limited"):
            add(3,"P1 đã đọc được tên nhưng một số trường chi tiết của bản ghi chưa khớp dữ liệu gốc.","Em đối chiếu từng trường với định dạng tệp.")
        desc={"tree":["thứ tự của các nút trong cây tìm kiếm","số người sinh trong năm yêu cầu","tập nút còn lại sau khi loại người không tham gia trận"],
              "battle":["thứ tự danh sách các trận","số trận trong khoảng năm kể cả hai đầu mút","danh sách sau khi lọc theo vị tướng"],
              "list":["thứ tự danh sách sau khi tạo","kết quả tìm người nhiều tuổi nhất","danh sách sau khi xóa các nút cùng quốc tịch"]}[k]
        for i,what in enumerate(desc,2):
            state=x["parts"].get(str(i))
            if str(i) in x["missing"]:
                add(6,f"P{i} chưa có đầy đủ phần cài đặt hàm theo yêu cầu.","Em thử đối chiếu phần định nghĩa hàm với chức năng của câu này.")
            elif state=="wrong":
                add(8,f"Ở P{i}, {what} khác kết quả mong đợi trong ca thử.","Em hãy mô phỏng từng bước xử lý trên một cấu trúc nhỏ.")
            elif state in ("time","crash"):
                reason="không kết thúc đúng hạn" if state=="time" else "dừng bất thường"
                add(4 if state=="time" else 3,f"Ở P{i}, chương trình {reason} khi kiểm tra {what}.","Em hãy theo dõi trạng thái các con trỏ trong từng bước duyệt.")
        return obs
    t=x["raw"]["tests"]
    c=x["counts"]
    if x["pow"]:
        add(8,"Bài có sử dụng hàm tính lũy thừa có sẵn trái với ràng buộc của đề.","Em thử suy nghĩ cách tính lũy thừa bằng các phép toán cơ bản.")
    if x["hard"]:
        add(9,"Mã có dấu hiệu xử lý riêng các giá trị cụ thể của bài thay vì áp dụng quy tắc chung.","Em thử đối chiếu với một đầu vào chưa xuất hiện trong ví dụ.")
    if c["case"] or c["format"]:
        add(2,"Phần xuất có kết quả khác quy ước về cách viết hoặc có thêm nội dung ngoài yêu cầu.","Em so sánh trực tiếp định dạng kết quả với ví dụ của đề.")
    if x["good"]:
        if not x["eff"]:
            add(8,"Việc duyệt lồng nhau khi loại trùng có thể tốn nhiều thời gian trên dãy lớn.","Em thử ước lượng số lần so sánh khi dãy không có phần tử trùng.")
        return obs
    if c["time"]:
        add(4,"Chương trình chưa kết thúc đúng hạn trên ca thử, có dấu hiệu vòng lặp không tiến tới điều kiện dừng.","Em theo dõi giá trị biến điều khiển sau từng lượt lặp.")
    if c["crash"]:
        add(5 if k!="arm" else 3,"Chương trình dừng bất thường khi xử lý dữ liệu thử, nên không tạo được kết quả đầy đủ.","Em thử kiểm tra giới hạn truy cập dữ liệu và các phép tính ở ca biên.")
    if c["silent"] and not c["wrong"]:
        add(2,"Ở một số ca thử, chương trình không xuất ra kết quả cần thiết.","Em kiểm tra xem mọi nhánh xử lý đều tạo đầu ra hay chưa.")
    if c["wrong"]:
        idx=t.index("wrong")
        if k=="arm":
            detail="Phần kiểm tra số Armstrong cho kết luận sai ở một số đầu vào."
            hint="Em thử theo dõi số chữ số, số mũ và tổng tích lũy qua từng chữ số."
            if idx==0:
                detail="Phần kiểm tra số Armstrong chưa đúng với trường hợp có bốn chữ số."
        elif k=="name":
            detail="Phần ghép tiền tố chưa luôn tạo được tên đăng nhập nhỏ nhất theo thứ tự từ điển."
            hint="Em thử so sánh hai kết quả chỉ khác nhau ở độ dài tiền tố thứ nhất, kể cả khi ký tự đầu tiên khác biệt nằm ở cuối."
            if idx in (2,3,4,9,13,14):
                detail="Khi các ký tự cần so sánh trùng nhau, phần chọn tiền tố có thể cho tên đăng nhập chưa nhỏ nhất."
        else:
            detail="Phần loại trùng chưa cho đúng số lượng hoặc thứ tự xuất hiện đầu tiên của các phần tử."
            hint="Em hãy mô phỏng sự thay đổi của dãy khi có nhiều phần tử trùng liên tiếp và khi chúng nằm cách xa nhau."
            if idx==0:
                detail="Khi mọi phần tử giống nhau, số lượng hoặc dãy sau khi loại trùng chưa chính xác."
        add(3,detail,hint)
        if x["func"] and k=="arm" and x.get("review")==6:
            add(6,"Phần tính toán được tách thành hàm nhưng kết quả tổng hợp chưa nhất quán.","Em thử đối chiếu dữ liệu vào và ra ở mỗi lần gọi hàm.")
        if x["f"]>=.8:
            add(7,"Một số trường hợp biên vẫn còn sai dù phần lớn ca thử đã đạt.","Em so sánh các ca sát giới hạn với trường hợp thông thường.")
        elif x["loop"] and k!="name" and x.get("review")==4:
            add(4,"Kết quả xử lý lặp trên các phần tử chưa nhất quán.","Em theo dõi giá trị biến lặp qua từng bước.")
    return obs


def labels_for(x,arm):
    reasons=diagnosis(x)
    labels=list(dict.fromkeys(d[0] for d in reasons))
    if not labels:
        return []
    primary=labels[0]
    predicted=x.get('review',x['model'][6])
    if arm==0:
        return [primary]
    if arm==1:
        return labels[:2]
    if arm==2:
        supported=(predicted not in (0,primary,1,10) and x["compiled"] and
                   (predicted!=4 or x["loop"]) and (predicted!=6 or x["multi"] or x["func"]) and
                   (predicted!=9 or x["hard"]) and (predicted!=7 or x["f"]>=.7))
        return labels[:1]+([predicted] if supported else [])
    if not x["compiled"]:
        return labels[:2] if 9 in labels else [primary]
    if x["blocked"] and primary==3 and predicted==4 and x["loop"]:
        return [primary,4]
    if primary==3 and x["kind"]=="arm" and x["func"] and predicted==6:
        return [3,6]
    if len(labels)>1 and labels[1] in (predicted,7,9):
        return labels[:2]
    return [primary]


def feedback(x,labels,level,arm):
    if level==1:
        if labels:
            return ("Bài làm vẫn còn điểm chưa khớp với yêu cầu. Em thử tự kiểm tra lại nhé."
                    if arm==0 or x["blank"] else "Em đã có bài làm, nhưng kết quả vẫn cần được xem lại. Em thử đối chiếu thêm với đề nhé.")
        return ("Bài làm của em có kết quả tốt trên các ca đã thử. Em tiếp tục phát huy nhé."
                if arm==0 else "Em làm tốt ở các trường hợp đã kiểm tra rồi, hãy tiếp tục phát huy nhé.")
    reasons=[d for d in diagnosis(x) if d[0] in labels]
    if not reasons:
        if x["multi"] and not x["pass1"]:
            return "Chưa đủ bằng chứng để xác nhận kết quả ở phần đọc tệp và các câu phụ thuộc."
        detail="Các kết quả đã kiểm tra phù hợp với yêu cầu của đề. Chưa phát hiện lỗi cụ thể trên các ca này."
        if level>=3:
            detail+=" "+{"arm":"Em có thể thử thêm các số có chữ số không ở giữa để tự kiểm chứng.",
                          "name":"Em có thể thử thêm các cặp tên có nhiều ký tự trùng nhau.",
                          "uniq":"Em có thể kiểm tra thêm dãy có các giá trị âm và phần tử lặp cách xa nhau."}.get(x["kind"], "Em có thể thử thêm với một tệp dữ liệu khác.")
        return detail
    main=reasons[0]
    details=[main[1]]
    if arm==1 and len(reasons)>1 and not (x["blocked"] and reasons[1][0]==2):
        details.append(reasons[1][1])
    if level>=3:
        if not x["multi"] and x["compiled"] and not x["good"]:
            tests=x["raw"]["tests"]
            i=next((i for i,v in enumerate(tests) if v not in ("ok","case","format")),None)
            if i is not None:
                value=next(pair[0] for j,pair in enumerate(cases(x["kind"])) if j==i)
                if len(value)<65:
                    display=" ".join(value.splitlines()[1:]) if x["kind"]=="uniq" else value.strip()
                    details.append("Em có thể thử lại với "+("dãy " if x["kind"]=="uniq" else "đầu vào ")+display+".")
        details.append(main[2])
    return " ".join(details)
