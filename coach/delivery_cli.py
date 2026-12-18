"""Create or verify a delivery sheet for a local file without a browser upload."""
import argparse
from pathlib import Path
import sys

from .delivery import identify_file, manifest, verify


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra bản xuất trên máy. Không gửi dữ liệu.")
    modes = parser.add_subparsers(dest="mode", required=True)
    create = modes.add_parser("create", help="Tạo phiếu mới, giữ nguyên tệp đã có.")
    check = modes.add_parser("verify", help="So bản xuất với phiếu JSON.")
    for mode in (create, check):
        mode.add_argument("audio", type=Path)
        mode.add_argument("sheet", type=Path)
    for field in ("project", "version", "credits", "sources", "reviewer"):
        create.add_argument("--" + field, required=True)
    args = parser.parse_args(argv)
    try:
        asset = identify_file(args.audio)
        print(f"{asset.name} · {asset.container} {asset.subtype} · {asset.channels} kênh · "
              f"{asset.rate} Hz · {asset.frames / asset.rate:.3f} s")
        print("SHA-256", asset.sha256)
        if args.mode == "create":
            if args.sheet.suffix.lower() != ".json":
                raise ValueError("Phiếu mới cần đuôi .json.")
            data = manifest(asset, args.project, args.version, args.credits, args.sources, args.reviewer)
            with args.sheet.open("xb") as target:
                target.write(data)
            print("Đã tạo phiếu. Đối chiếu riêng với người duyệt và nghe lại đầu, cuối tệp.")
        else:
            with args.sheet.open("rb") as source:
                fields, changes = verify(asset, source.read(65537))
            print(f"{fields['project']} · {fields['version']}")
            if changes:
                print("Các mục khác phiếu · " + ", ".join(changes), file=sys.stderr)
                return 1
            print("Tên, mã tệp và thông số khớp. Kiểm tra riêng credit, quyền sử dụng và người duyệt.")
    except FileExistsError:
        print("Phiếu đã tồn tại. Chọn tên mới để giữ nguyên phiếu cũ.", file=sys.stderr)
        return 2
    except (OSError, ValueError) as exc:
        print(f"Không thể xử lý. {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
