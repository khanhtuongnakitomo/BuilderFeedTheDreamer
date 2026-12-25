# BuilderFeedTheDreamer · V1

Harness cho Track 2 (Builder) của VNPT AI Hackathon 2026. Bản `1.0.0` dùng V Pro mặc định. Lệnh `v1` chạy **một bài mẫu D4** và trả điểm từ bộ chấm trên máy. Mỗi lần chạy V1 sẽ dùng token của đội.

> **Track Dreamer:** thư mục [`sparry/`](sparry/README.md) chứa prototype Sparry, đặt tạm ở repo này. Hồ sơ đề xuất và slide nằm trong [`sparry/proposal/`](sparry/proposal/README.md), còn ghi chú bàn giao để làm tiếp trên máy khác nằm trong [`sparry/HANDOFF.md`](sparry/HANDOFF.md). Sparry chạy độc lập, có thư viện và lệnh riêng, không dùng chung gì với harness Track 2 bên dưới.

## Cài lần đầu

Chuẩn bị [uv](https://docs.astral.sh/uv/getting-started/installation/), Docker chạy Linux containers, Docker Compose và Buildx. Theo starter kit, máy cần ít nhất 8 GB RAM, khoảng 30 GB đĩa trống và kết nối đến gateway VNPT. Lần đầu cần mạng để cài Python 3.12, thư viện và tải các Docker image còn thiếu.

**Nếu nhận ZIP bàn giao của đội**, giải nén vào đường dẫn ngắn và mở terminal tại thư mục chứa `setup.cmd`. Bên trong đã có kit gốc.

**Nếu làm việc qua Git**, dùng Git có hỗ trợ SHA-256 để clone.

```sh
git clone https://github.com/khanhtuongnakitomo/BuilderFeedTheDreamer.git
cd BuilderFeedTheDreamer
```

Đặt `vnptai-track2-kit-public-100.zip` tải từ [cổng cuộc thi](https://hackathon.vnptai.io/) hoặc lấy từ ZIP bàn giao cạnh `setup.cmd`. Giữ nguyên file ZIP để có thể chạy lại setup.

Đặt `api-keys.json` được cấp quyền ở cùng cấp với `setup.cmd`. Có thể bỏ qua bước này nếu chỉ chạy Oracle và unit test. Đừng gửi key qua issue, chat hoặc Git. Các lệnh bên dưới tự chuyển vào `kit/` khi cần và tự chọn môi trường ảo.

**Windows · PowerShell**

```powershell
.\setup.cmd
.\track2.cmd doctor
.\track2.cmd v1
```

**Linux x86_64 hoặc Ubuntu trong WSL**

```bash
sh ./setup.sh
sh ./track2.sh doctor
sh ./track2.sh v1
```

Trên WSL, chạy `docker version` ngay trong Ubuntu để kiểm tra có phần Server. Nếu chưa có, dùng PowerShell với Docker Desktop hoặc kiểm tra tích hợp Docker cho distro. Mỗi hệ chạy setup riêng, lần lượt dùng `.venv/win` và `.venv/linux`.

**Khi chưa có key**, chỉ chạy setup và lệnh sau. Oracle dùng lời giải mẫu của BTC để kiểm tra Docker và bộ chấm. Điểm kỳ vọng là 1,0.

```powershell
.\track2.cmd run -p tasks/examples/d2.tra-nhieu-ma.s0004 -a oracle -n 1
```

Trên Linux thay `.\track2.cmd` bằng `sh ./track2.sh` và `.\.venv\win\Scripts\python.exe` bằng `.venv/linux/bin/python` trong các ví dụ dưới đây.

## Chỉnh môi trường

- Setup kiểm tra SHA-256 của kit, chỉ bổ sung file thiếu, cài các gói từ `requirements.lock` và chạy `uv pip check`. Nếu file gốc đã đổi, setup dừng và chỉ ra file xung đột. Giữ lại phần đã sửa và thử lại trong thư mục sạch.
- Setup đọc trường `llmVirtualKey` trong `api-keys.json` để tạo `kit/.env.team` nếu chưa có. Nếu đã có file này, setup giữ nguyên. Khi đổi key, sửa trực tiếp `VNPTAI_API_KEY` trong **`kit/.env.team`** rồi chạy lại `doctor`.
- Có thể tự tạo bằng `Copy-Item .env.example kit/.env.team` hoặc `cp .env.example kit/.env.team` khi file đích chưa tồn tại. Điền key cục bộ và đối chiếu gateway cùng danh sách model với tài liệu đội. Mẫu được commit phải luôn để trống key.
- `doctor` kiểm tra Harbor, Docker, các image, gateway, danh sách model và bộ task. Nếu chỉ lỗi gateway, kiểm tra file env, quyền của key và mạng.
- `api-keys.json`, `kit/.env.team`, dữ liệu thi, log, kết quả đo và môi trường ảo đều được loại khỏi Git. Khi cần báo lỗi, chỉ chia sẻ tên task, loại lỗi và thông số đã lọc.

## Thử nghiệm với harness

Mã chạy trực tiếp từ [kit/team/agent.py](kit/team/agent.py). Đổi prompt trong `SYSTEM`, công cụ trong `act` và `read_image`, vòng lặp trong `V1Agent.run`. Thay đổi Python trong `kit/team/` có hiệu lực ở lượt chạy kế tiếp. Giữ nguyên `kit/track2.json`, `kit/tasks/`, bộ chấm và các job đã chạy.

| Tuỳ chọn của V1 | Mặc định | Tác dụng |
| --- | --- | --- |
| `--ak model_alias=v-pro` | `v-pro` | Chọn `v-swift`, `v-flash` hoặc `v-pro` trong danh sách đã được cấp |
| `--ak max_steps=20` | 20 | Số lần gọi model tối đa mỗi lượt |
| `--ak timeout_sec=570` | 570 giây | Ngân sách agent trong giới hạn 600 giây của bài mẫu |
| `--ak max_tokens=4096` | 4.096 | Giới hạn đầu ra mỗi phản hồi |

V1 hỗ trợ shell trong container và đọc PNG/JPEG tối đa 2 MiB. Lịch sử giữ 5 cặp trao đổi gần nhất. Mỗi bước ghi nội dung phản hồi và ID vào `agent/trajectory.json` của lượt chạy. Bản này chưa có công cụ điều khiển GUI chuyên dụng.

**Chạy một bài với model khác** bằng lệnh `run`. Tuỳ chọn `-n 1` chạy tuần tự.

```powershell
.\track2.cmd run -p tasks/examples/d2.tra-nhieu-ma.s0004 --agent-import-path team.agent:V1Agent --ak model_alias=v-flash -n 1
```

**Chạy cả sáu bài mẫu và đọc kết quả** khi đã sẵn sàng dùng thêm quota. Chọn tên job mới cho mỗi lần đo.

```powershell
.\track2.cmd run -p tasks/examples --agent-import-path team.agent:V1Agent --ak model_alias=v-pro -n 1 --job-name v1-pro-01
.\.venv\win\Scripts\python.exe scripts/scores.py kit/jobs/v1-pro-01
```

`scores.py` chỉ đọc các lượt đã có `result.json`. Điểm trung bình chỉ tính lượt có `reward_valid=true` và có điểm. Dấu `-` nghĩa là thiếu số liệu. `agent_s` đo thời gian agent, không gồm dựng môi trường và chấm. Token là input cộng output được ghi ở kết quả từng lượt, có thể thiếu lần gọi lỗi hoặc retry. So sánh cùng tập bài và số lượt hợp lệ. `-a terminus-2` chọn agent tham chiếu của Harbor, có hành vi khác V1.

## Kiểm thử và nâng phiên bản

Chạy unit test sau setup, không cần Docker hoặc key thật.

```powershell
.\.venv\win\Scripts\python.exe -B -m unittest discover -s tests -v
```

Khi đổi thư viện, sửa [requirements.in](requirements.in), tạo lại lock và chạy setup cùng bộ test trong thư mục sạch. Bản này dùng Harbor 0.27.0 theo kit `public-100`. Mã SHA-256 của ZIP nằm trong [scripts/setup.py](scripts/setup.py). Đối chiếu lại bản phát hành của BTC trước khi nâng kit.

```sh
uv pip compile requirements.in --python-version 3.12 --universal --generate-hashes --no-header --output-file requirements.lock
```

## Trước vòng public

Đọc `kit/README.md` sau setup. Sáu bài mẫu có bộ chấm cục bộ. Bộ 100 bài public chỉ được chấm trên cổng thi. Các lệnh trên chỉ chạy bài mẫu.

Dùng `.\track2.cmd batch run --help` để xem cú pháp. Mỗi batch chính thức cần mã riêng. Nếu bị ngắt, dùng `batch resume` với cùng mã, giữ nguyên log và kết quả. Khi đóng gói, dùng `submit pack` đúng một batch theo hướng dẫn BTC. Chỉ dùng ZIP bàn giao code để phát triển trong đội.
