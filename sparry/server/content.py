"""Java OOP knowledge graph for the prototype.

Written for the demo and NOT yet approved by a lecturer. Every question stands on its own, without
line numbers, so it still works when a student pastes different code.

Per concept: name, summary, importance, needs / confused_with links, lines in the sample code,
question (about the sample), generic (no matching code), stretch, angle, counter, again, ideas.
Per idea: text (what a good answer includes), points, ask (follow-ups), hints, explain (backup).
"""

SOURCE = "Nội dung mẫu Java OOP của Sparry (chưa có giảng viên duyệt)"

SAMPLE_CODE = """import java.util.*;

class Animal {
    private String name;

    Animal(String name) { this.name = name; }

    String getName() { return name; }

    void speak() { System.out.println("..."); }
}

class Dog extends Animal {
    Dog(String name) { super(name); }

    @Override
    void speak() { System.out.println(getName() + ": Gâu gâu"); }

    void speak(int times) {
        for (int i = 0; i < times; i++) speak();
    }
}

public class Main {
    public static void main(String[] args) {
        Animal a = new Dog("Mực");
        a.speak();

        List<String> names = new ArrayList<>();
        for (String n : args) {
            if (!names.contains(n)) names.add(n);
        }
    }
}
"""

CONCEPTS: dict[str, dict] = {
    "class_object": {
        "name": "Class và object",
        "summary": "Class là bản thiết kế, object là thực thể được tạo ra từ bản thiết kế đó.",
        "importance": 2, "needs": [], "confused_with": [], "lines": [3, 11],
        "question": "Trong code có class Animal, và ở hàm main em viết new Dog. Theo em, class và object khác nhau thế nào?",
        "generic": "Theo em, class và object khác nhau thế nào? Em lấy ví dụ từ code của mình nhé.",
        "stretch": "Nếu em tạo hai object từ cùng một class rồi đổi tên một object, object kia có đổi theo không? Vì sao?",
        "angle": "Thử nhìn góc khác nhé: nếu chỉ viết class mà không bao giờ gọi new, thì chương trình có object nào không?",
        "counter": "Giả sử class chính là object. Vậy khi em gọi new hai lần với hai tên khác nhau, vì sao mỗi cái lại giữ được một tên riêng?",
        "again": "Đổi ví dụ nhé: ứng dụng quản lý thư viện có class Book. Em chỉ ra đâu là class, đâu là object, và chúng khác nhau ở điểm nào?",
        "ideas": {
            "blueprint": {
                "text": "Class là khuôn mẫu, bản thiết kế mô tả thuộc tính và phương thức",
                "points": 3,
                "ask": ["Vậy bản thân class dùng để làm gì?", "Trong một class thường có những gì?"],
                "hints": ["Em thử so sánh class với bản vẽ của một ngôi nhà.", "Bản vẽ mô tả ngôi nhà có gì, nhưng mình có ở trong bản vẽ được không?"],
                "explain": "Class giống như bản vẽ ngôi nhà: nó mô tả object sẽ có dữ liệu gì và làm được gì.",
            },
            "instance": {
                "text": "Object là thực thể cụ thể được tạo từ class bằng new, có dữ liệu riêng",
                "points": 3,
                "ask": ["Lệnh new tạo ra cái gì?", "Mỗi lần tạo như vậy thì dữ liệu của chúng liên quan với nhau thế nào?"],
                "hints": ["Em nhìn vào từ khóa new trong code.", "Sau khi new chạy xong, trong bộ nhớ có thêm một thứ có tên riêng của nó. Đó là gì?"],
                "explain": "Mỗi lần gọi new, Java tạo một object thật trong bộ nhớ, có dữ liệu riêng, không dùng chung với object khác.",
            },
        },
    },
    "encapsulation": {
        "name": "Đóng gói (encapsulation)",
        "summary": "Giấu dữ liệu bên trong class và chỉ cho truy cập qua phương thức.",
        "importance": 1, "needs": ["class_object"], "confused_with": [], "lines": [4, 8],
        "question": "Vì sao biến name được để private, rồi lại có thêm hàm getName?",
        "generic": "Vì sao người ta thường để biến trong class là private rồi viết hàm để đọc hoặc sửa nó?",
        "stretch": "Nếu sau này em muốn cấm đặt tên rỗng, thì việc để private giúp em sửa code ở những chỗ nào?",
        "angle": "Thử nhìn góc khác nhé: nếu đổi private thành public thì chuyện gì không hay có thể xảy ra?",
        "counter": "Giả sử private chỉ để cho đẹp. Vậy thử tưởng tượng class khác gán số dư tài khoản thành số âm. Điều gì ngăn được việc đó?",
        "again": "Đổi ví dụ nhé: class BankAccount có biến balance. Em sẽ để balance là private hay public, và vì sao?",
        "ideas": {
            "hide": {
                "text": "private ngăn code bên ngoài class truy cập hoặc sửa trực tiếp dữ liệu",
                "points": 3,
                "ask": ["Từ khóa private ảnh hưởng đến ai?", "Class khác có gọi thẳng biến đó được không?"],
                "hints": ["Em thử nghĩ xem class Main có viết được a.name không.", "Từ private nghĩa là riêng tư. Vậy ai được phép chạm vào biến đó?"],
                "explain": "Biến private chỉ dùng được bên trong chính class đó, nên code bên ngoài không thể sửa trực tiếp.",
            },
            "control": {
                "text": "Truy cập qua phương thức giúp kiểm soát, kiểm tra dữ liệu và dễ thay đổi về sau",
                "points": 3,
                "ask": ["Đi qua một hàm thì có lợi gì hơn so với truy cập thẳng?", "Khi cần đặt thêm quy định cho dữ liệu, em sẽ đặt ở đâu?"],
                "hints": ["Em nghĩ xem trong một hàm mình viết thêm được gì trước khi trả về hoặc gán dữ liệu.", "Ví dụ có ai đó đặt tên rỗng. Mình có thể chặn ở đâu?"],
                "explain": "Khi mọi thứ đi qua một hàm, em có một chỗ duy nhất để kiểm tra dữ liệu và thay đổi cách làm mà không ảnh hưởng nơi khác.",
            },
        },
    },
    "inheritance": {
        "name": "Kế thừa (inheritance)",
        "summary": "Lớp con dùng lại và mở rộng lớp cha.",
        "importance": 2, "needs": ["class_object"], "confused_with": [], "lines": [13, 14],
        "question": "Vì sao em cho Dog extends Animal? Bỏ chữ extends đi thì sao?",
        "generic": "Từ khóa extends giúp em điều gì? Nếu bỏ nó đi thì sao?",
        "stretch": "Có nên cho class Car kế thừa class Engine chỉ để dùng lại code không? Vì sao?",
        "angle": "Thử nhìn góc khác nhé: Dog không khai báo getName, vậy vì sao vẫn gọi được getName?",
        "counter": "Giả sử lớp con không nhận gì từ lớp cha. Vậy hàm getName mà Dog đang gọi đến từ đâu?",
        "again": "Đổi ví dụ nhé: em có class Employee, và cần thêm class Manager. Em sẽ dùng kế thừa thế nào, và được lợi gì?",
        "ideas": {
            "reuse": {
                "text": "Lớp con dùng lại được thuộc tính, phương thức của lớp cha mà không cần viết lại",
                "points": 3,
                "ask": ["Lớp con nhận được gì từ lớp cha?", "Nhờ vậy code của em bớt được điều gì?"],
                "hints": ["Em tìm xem hàm getName được viết ở class nào.", "Hàm đó chỉ viết một lần, nhưng có mấy class dùng được nó?"],
                "explain": "Nhờ extends, lớp con dùng lại được những gì lớp cha cho phép, nên em không phải viết lại code giống nhau.",
            },
            "is_a": {
                "text": "Kế thừa thể hiện quan hệ là một (is-a), ví dụ Dog là một Animal",
                "points": 3,
                "ask": ["Quan hệ giữa hai class này nói bằng lời thì là gì?", "Khi nào thì hai class không nên kế thừa nhau?"],
                "hints": ["Em thử ghép câu: Dog, gì đó, Animal.", "Chó là một con vật. Vậy câu đó còn đúng với xe hơi và động cơ không?"],
                "explain": "Kế thừa hợp lý khi nói được câu lớp con là một lớp cha, ví dụ chó là một con vật.",
            },
        },
    },
    "overriding": {
        "name": "Ghi đè (method overriding)",
        "summary": "Lớp con viết lại phương thức của lớp cha với cùng tên và cùng tham số.",
        "importance": 3, "needs": ["inheritance"], "confused_with": ["overloading"], "lines": [16, 17],
        "question": "Hàm speak trong Dog có ghi Override. Hàm này đang làm gì với hàm speak của Animal?",
        "generic": "Override một phương thức nghĩa là gì? Em chỉ ra trong code của mình nếu có nhé.",
        "stretch": "Nếu em gõ nhầm tên hàm thành speek nhưng vẫn giữ chữ Override phía trên, chuyện gì xảy ra?",
        "angle": "Thử nhìn góc khác nhé: nếu xóa hẳn hàm speak trong Dog thì gọi speak trên một con chó sẽ in ra gì?",
        "counter": "Mình so sánh nhé: một hàm speak không có tham số, và một hàm speak nhận vào số lần. Hàm nào thay thế hàm của lớp cha, hàm nào chỉ là trùng tên?",
        "again": "Đổi ví dụ nhé: class Shape có hàm area trả về 0. Em viết class Circle thế nào để area tính đúng, và cách đó gọi là gì?",
        "ideas": {
            "replace": {
                "text": "Lớp con viết lại, thay thế cách hoạt động của phương thức lớp cha",
                "points": 4,
                "ask": ["Vậy khi gọi speak trên một con chó thì phần code nào chạy?", "Hàm của lớp cha lúc đó có vai trò gì?"],
                "hints": ["Em nhìn hai hàm speak ở hai class và so sánh chúng in ra gì.", "Khi con có cách làm riêng, Java sẽ ưu tiên cách của cha hay của con?"],
                "explain": "Override nghĩa là lớp con đưa ra cách làm riêng cho một hàm lớp cha đã có, và object của lớp con sẽ dùng cách riêng đó.",
            },
            "same_signature": {
                "text": "Phải cùng tên và cùng danh sách tham số với phương thức của lớp cha",
                "points": 3,
                "ask": ["Hai hàm đó phải giống nhau ở điểm nào?", "Nếu đổi phần trong ngoặc của hàm thì còn là override không?"],
                "hints": ["Em so sánh dòng khai báo của hai hàm speak.", "Tên hàm giống nhau rồi, vậy phần trong ngoặc thì sao?"],
                "explain": "Để override, hàm ở lớp con phải cùng tên và cùng tham số với hàm ở lớp cha. Khác tham số thì đó là một hàm khác.",
            },
        },
    },
    "overloading": {
        "name": "Nạp chồng (method overloading)",
        "summary": "Nhiều phương thức cùng tên nhưng khác tham số.",
        "importance": 1, "needs": ["class_object"], "confused_with": ["overriding"], "lines": [19, 21],
        "question": "Trong Dog có hai hàm cùng tên speak. Vì sao Java không báo lỗi?",
        "generic": "Vì sao Java cho phép hai hàm cùng tên trong một class? Cần điều kiện gì?",
        "stretch": "Nếu hai hàm cùng tên, cùng tham số, chỉ khác kiểu trả về thì có được không? Vì sao?",
        "angle": "Thử nhìn góc khác nhé: khi em gọi speak với số 3, Java dựa vào đâu để chọn hàm?",
        "counter": "Giả sử chỉ cần tên giống nhau là thay thế nhau. Vậy sau khi có hàm speak nhận số lần, vì sao gọi speak không tham số vẫn chạy được?",
        "again": "Đổi ví dụ nhé: em muốn hàm add cộng được hai số, và cũng cộng được ba số. Em viết thế nào, và cách đó gọi là gì?",
        "ideas": {
            "params": {
                "text": "Cùng tên nhưng khác danh sách tham số (số lượng hoặc kiểu)",
                "points": 3,
                "ask": ["Hai hàm đó khác nhau ở điểm nào?", "Phải khác ở phần nào của hàm thì mới hợp lệ?"],
                "hints": ["Em nhìn vào phần trong ngoặc của hai hàm.", "Một hàm không nhận gì, hàm kia nhận một số. Điều đó giúp Java làm gì?"],
                "explain": "Java phân biệt các hàm cùng tên bằng tham số: khác số lượng hoặc khác kiểu thì là những hàm khác nhau.",
            },
            "compile_time": {
                "text": "Trình biên dịch chọn hàm phù hợp dựa vào đối số khi gọi, tức là lúc biên dịch",
                "points": 2,
                "ask": ["Việc chọn hàm nào được quyết định khi nào?", "Ai là bên quyết định hàm nào sẽ được gọi?"],
                "hints": ["Em nghĩ xem lúc em viết lời gọi hàm thì đã biết đối số chưa.", "Nếu đã biết ngay từ lúc viết code, thì có cần chờ đến lúc chạy không?"],
                "explain": "Vì đối số đã rõ ngay trong lời gọi, trình biên dịch chọn được hàm phù hợp trước khi chương trình chạy.",
            },
        },
    },
    "polymorphism": {
        "name": "Đa hình (polymorphism)",
        "summary": "Một lời gọi qua kiểu cha, nhưng chạy theo kiểu thật của object.",
        "importance": 3, "needs": ["overriding"], "confused_with": ["overloading"], "lines": [26, 27],
        "question": "Biến a có kiểu Animal, nhưng được gán một object Dog. Khi gọi speak trên a thì in ra gì, và vì sao?",
        "generic": "Khi một biến kiểu lớp cha giữ object của lớp con rồi gọi một hàm đã được override, hàm nào sẽ chạy? Vì sao?",
        "stretch": "Cũng với biến a kiểu Animal đó, em gọi speak với số 3 được không? Vì sao?",
        "angle": "Thử nhìn góc khác nhé: nếu gán cho a một object Cat có hàm speak riêng, dòng gọi speak có phải sửa không?",
        "counter": "Giả sử Java nhìn vào kiểu của biến. Vậy vì sao biến kiểu Animal lại in ra tiếng của con chó?",
        "again": "Đổi ví dụ nhé: một danh sách kiểu Shape chứa cả Circle và Square. Khi gọi area cho từng phần tử thì hàm nào chạy, và lợi ích là gì?",
        "ideas": {
            "runtime_type": {
                "text": "Hàm được chạy phụ thuộc vào kiểu thật của object (Dog) lúc chạy, không phải kiểu của biến (Animal)",
                "points": 4,
                "ask": ["Java dựa vào đâu để chọn hàm nào sẽ chạy?", "Kiểu của biến và kiểu của object, cái nào quyết định?"],
                "hints": ["Em nhìn phía bên phải dấu bằng: object thật được tạo ra là gì?", "Biến chỉ là cái nhãn. Vậy thứ thật sự nằm trong bộ nhớ là con gì?"],
                "explain": "Lúc chạy, Java nhìn vào object thật đang nằm trong biến. Object là Dog nên hàm của Dog được gọi, dù biến có kiểu Animal.",
            },
            "benefit": {
                "text": "Nhờ đó viết code chung cho kiểu cha, thêm lớp con mới mà không phải sửa code cũ",
                "points": 3,
                "ask": ["Viết như vậy thì có lợi gì?", "Khi có thêm loài mới, phần code nào phải thay đổi?"],
                "hints": ["Em tưởng tượng có thêm Cat và Bird cũng cần kêu.", "Nếu dùng một vòng lặp cho mọi Animal, thì thêm loài mới có phải sửa vòng lặp không?"],
                "explain": "Em viết code một lần cho kiểu cha. Sau này thêm lớp con mới, đoạn code đó vẫn chạy đúng mà không cần sửa.",
            },
        },
    },
    "list_vs_set": {
        "name": "Chọn List hay Set",
        "summary": "List phải duyệt để tìm, HashSet thường tìm gần như ngay.",
        "importance": 1, "needs": [], "confused_with": [], "lines": [29, 32],
        "question": "Vì sao em dùng danh sách để kiểm tra tên bị trùng?",
        "generic": "Khi cần kiểm tra một phần tử đã có hay chưa, em sẽ dùng List hay Set? Vì sao?",
        "stretch": "Có khi nào em vẫn chọn List thay vì HashSet không?",
        "angle": "Thử nhìn góc khác nhé: nếu có một triệu tên thì đoạn kiểm tra này hoạt động ra sao?",
        "counter": "Giả sử danh sách biết ngay vị trí của mọi tên. Vậy nếu tên cần tìm nằm ở cuối một triệu tên, hàm contains phải làm gì để đến được đó?",
        "again": "Đổi ví dụ nhé: chương trình mới cần kiểm tra tên đăng nhập đã có người dùng chưa. Em sẽ dùng gì, và vì sao?",
        "ideas": {
            "scan": {
                "text": "List kiểm tra lần lượt từng phần tử khi tìm (contains)",
                "points": 4,
                "ask": ["Hàm contains trên danh sách hoạt động thế nào?", "Để biết một tên chưa có, nó phải xem những gì?"],
                "hints": ["Em nhìn vào chỗ gọi contains.", "Nếu tên nằm ở cuối danh sách, nó phải đi qua bao nhiêu tên?"],
                "explain": "Khi tìm trong danh sách, Java so sánh lần lượt từng phần tử cho đến khi gặp hoặc hết danh sách.",
            },
            "slower": {
                "text": "Càng nhiều dữ liệu thì càng chậm",
                "points": 3,
                "ask": ["Khi nào thì điều đó trở thành vấn đề?", "Nếu dữ liệu lớn gấp 100 lần thì sao?"],
                "hints": ["Em thử so sánh mười tên với một triệu tên.", "Mỗi tên mới lại phải so với tất cả tên cũ. Vậy tổng số lần so sánh tăng thế nào?"],
                "explain": "Vì phải xem từng phần tử, danh sách càng dài thì mỗi lần tìm càng lâu.",
            },
            "set_fast": {
                "text": "Set hoặc HashSet thường tìm nhanh hơn nhiều vì không cần duyệt hết",
                "points": 3,
                "ask": ["Em có thể dùng cách nào khác ở đây, và vì sao?", "Có cách nào đỡ phải làm việc đó nhiều lần không?"],
                "hints": ["Mỗi lần kiểm tra, nó đang phải xem qua bao nhiêu phần tử?", "Em nghĩ đến một cấu trúc tìm thẳng tới phần tử, không cần xem lần lượt."],
                "explain": "HashSet thường tìm thẳng tới phần tử, nên đoạn kiểm tra vẫn nhanh dù dữ liệu tăng lên.",
            },
        },
    },
}

# Fixed lines. In Assessment every student hears the same neutral reply.
LINES = {
    "hello_learning": "Chào em, mình là Sparry. Mình sẽ hỏi về đoạn code này. Em cứ nói tự nhiên, cần nghĩ thì cứ nghĩ nhé.",
    "hello_assessment": "Chào em, mình là Sparry. Bài kiểm tra bắt đầu. Em trả lời bằng lời của mình, mình sẽ ghi nhận lại.",
    "ack": "Cảm ơn em, mình đã ghi nhận.",
    "sure": "Em chắc mấy phần, từ một đến năm?",
    "sure_short": "Em chắc mấy phần?",
    "good": "Đúng rồi.",
    "calm": "Em trả lời đúng rồi, cứ tự tin nhé.",
    "close": "Em đi đúng hướng rồi.",
    "rethink": "Mình thử nghĩ lại chỗ này nhé.",
    "no_worry": "Không sao, mình gợi ý nhé.",
    "explain": "Mình giải thích chỗ này nhé.",
    "move": "Mình sang câu tiếp theo nhé.",
    "back": "Mình quay lại phần nền tảng một chút nhé.",
    "wait": "Em cứ nghĩ thêm, khi nào sẵn sàng thì nói nhé.",
    "nudge": "Em cần thêm thời gian không?",
    "thinking": "Để mình nghĩ một chút.",
    "simple": "Em nói lại ý đó trong một câu đơn giản được không?",
    "example": "Em cho một ví dụ của riêng em được không?",
    "meaning": "Em nói rõ hơn, ý em là gì khi dùng từ đó?",
    "bye_learning": "Mình hỏi xong rồi. Em xem bản đồ mức hiểu nhé. Cảm ơn em.",
    "bye_assessment": "Bài vấn đáp đã xong. Kết quả sẽ do giảng viên xem và quyết định. Cảm ơn em.",
}

KEYTERMS = [
    "ArrayList", "HashSet", "List", "Set", "contains", "overriding", "override", "overloading", "overload",
    "polymorphism", "inheritance", "encapsulation", "abstraction", "interface", "class", "object", "method",
    "constructor", "extends", "super", "private", "public", "getter", "setter", "getName", "speak", "Animal",
    "Dog", "new", "compile", "runtime", "đa hình", "kế thừa", "đóng gói", "ghi đè", "nạp chồng", "lớp cha", "lớp con",
]
