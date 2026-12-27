"""Pedagogical concepts, shared by all courses. No lesson IDs or answer keys."""
from __future__ import annotations

from dataclasses import dataclass
import re

from .intent import fold


# "bộ" is not the action "bỏ", nor is the preposition "trong" a drum.
HOMOGRAPHS=re.compile(r"\b(?:bộ|trong|hài|định|chính)\b",re.I)


@dataclass(frozen=True)
class Concept:
    title: re.Pattern[str]
    cues: tuple[re.Pattern[str],...]


def term(raw: str) -> re.Pattern[str]:
    return re.compile(r"\b(?:"+raw+r")\b")


# Distinguish the action of the lesson from the symptom heard by the learner.
# Match any synonym within a group and require each group of a concept.
def idea(label: str, *phrases: str) -> Concept:
    return Concept(term(label),tuple(term(p) for p in phrases))


VOCAB=(
    idea("ban nghe trong tai|monitor","may tinh|daw|software|giao dien|card am thanh","nghe doi|tieng doi|toi sau|hai duong|hai tieng"),
    idea("chuc nang|not chung","nen|hop am|dem|hoa thanh","giu|cung|nguyen","not|cao do|pitch","vi tri|cam giac|vai tro|chuc nang"),
    idea("doi dap|call and response","be phu|be dap|cau dap|hat dap","cuoi|nhuong|tat|lan","dau chu|dau cau|phach mot|am tiet"),
    idea("be tren|giai dieu phu","be cao|be tren|doi am","vai|chiem|lan|tranh","giong|lead|vocal"),
    idea("song song|parallel","kenh phu|duong phu|nhanh|parallel","goc|nguon|mau|khac","keo|tat|bat|mute|solo"),
    idea("truy vet|thu vien","preset|tieng|am sac|patch","tao|dung lai|phuc hoi|tai tao|luu lai","ten|ghi|so|ghi chep"),
    idea("limiter|gioi han muc","limiter|gioi han (?:lam viec|can thiep|am luong|tin hieu)","dinh|peak|cu lon|bet|do dong|transient"),
    idea("qua thiet bi|kiem phong","vi tri|ngoi|di chuyen|cho ngoi|doi phong","u|phinh|bass|tram|room mode|cong huong","master|mix bus|toan bai|tong the"),
    idea("nhieu luot|chon take","thu them|thu lai|nhieu lan|nhieu luot","giong nhau|chon|tot hon|co hoi"),
    idea("doan dan|pre chorus","dan|pre chorus|lay da","diep khuc|chorus","can|bo|them|truoc"),
    idea("so lop|vai tro cua lop","kenh|lop|layer","vai|nhiem vu|chuc nang","mot|hai|nhieu|may"),
    idea("lead tam|lay hoi","hat|vocal|giong","tho|lay hoi|ngat hoi","not|cau|khe|khoang trong"),
    idea("xin nhan xet|cach hoi","hoi|khao sat|phan hoi","trung lap|thien lech|dan dat|khach quan","nguoi nghe|khach|khan gia"),
    idea("het thoi gian|han giao","xuat|render|ban giao","han|thoi gian|kip|tre","con lai|het|gap|cuoi"),
    idea("nhat ky thay doi|quay lui","phien|version|lan lap|phien ban","sua|thay doi|chinh","mo lai|quay lai|phuc hoi|rollback"),
    idea("khong giong|instrumental","lead|vocal|giong|loi","tat|bo|tach|mute","sot|van nghe|con nghe|con vang"),
    idea("luc danh|velocity","velocity|luc go|nhan phim|cuong do phim|luc danh","nhan phim|chi tiet|trong|kenh|chinh|cach|hat"),
    idea("hoi tho","hoi tho|lay hoi|got hoi|cat hoi|tieng hoi|het hoi|breath","giu|cat|got|dau chu|tieng|xu ly|xoa|tap am"),
    idea("bien ban","bien ban|tong ket|session log|nhat ky|ten clip|ten phien","thu|take|luot|phien|clip"),
    idea("trong tai|monitor","monitor|tai nghe|in ear|nghe truc tiep|tieng doi|qua may tinh|tieng truc tiep","ca si|monitor|truc tiep|tre|do tre|latency"),
    idea("nghe thu|preview","preview|ban nghe thu|duyet|ban nhap","giao|khach|noi dung|ten|gui|master|trich"),
    idea("808|duoi not","chong|dinh|de len|cham nhau|overlap","duoi|808|cat|release"),
    idea("nang tong|dich tong","nang|dich|transpose|ha tong","cao do|tong|giong|cao nhat"),
    idea("am vuc|tam giong","dich|vua giong|ca si|xuong|qua thap","cao nhat|cao do|am vuc|quang"),
    idea("trong am|phat am","phu am|nguyen am|trong am|dau chu","trong|go|beat|nhan|phach"),
    idea("be go|groove","dau gon|dau tieng|transient|doi tieng|thay tieng","luc|tre|som|nhun|sua not"),
    idea("rut lop|phep tru","bo|bot|giam|rut|tat","lop|layer","phach|nhip|noi|luong"),
    idea("bang mau|chat lieu","vang|reverb|khong gian","xa|gan|lech","lop|tieng|am sac"),
    idea("chi dao|take","cam xuc|nguoi ke|cach hat|cach doc|ngap ngung","luot|cau|take|thu"),
    idea("ve muc|automation","keo|ve|tu dong|thiet bi","muc|gain|am luong","tu|chu|nghia|loi"),
    idea("noi nghe|thiet bi","muc|nhe|ha|giam","gop kenh|mono|loa|tai nghe","mat|nhip|dau"),
    idea("phong cach","phong cach|hai canh|hai huong|style","dau|giu|nguyen|khac|brief"),
    idea("bot may|cu ma","cu phu|nhat phu|ghost|bot may|ngau nhien","luc|cham|deu|nhip"),
    idea("hai nen|nen hoa am","nen|hoa am","mau|doi nen|hai nen|reharmonize","lead|cau hat|giai dieu"),
    idea("mat trong ban phoi|nhuong giong","solo|nang|day|tang","giong|hat|loi","ro|mat|nho|chim"),
    idea("che lap|choi nhau","bo lop|tat lop|tat dem|solo|mute","tan so|masking|tranh|che|lan"),
    idea("chot bo cuc|cat giam","cat|rut|bo","thua|hut|bo cuc|gon","doan|cau|phan"),
    idea("hai huong|de xuat","nguoi nhan|khach|lua chon|doi chieu","muc|db|vang|gia","mat|doi|khac"),
    idea("ngan lai|diem nho","ngan|nhac lai|nho|nhan ra","lan hai|lan sau|lap lai|lan nua","muon|nhac lai|tap hat|thu hat"),
    idea("chat nen|chuyen dong","phim|synth|pad","giu|ngan|dung yen","luc|be mat|mau"),
    idea("chong lop|layer","nhan doi|chong|gap doi|double","day|muc|am luong","vi tri|cung|giong"),
    idea("doi mau","doi mau|ghep hai bai|doi chat","toc do|cao do|cau|doan"),
    idea("ra khoi vong lap|thoat loop","chep|nhan doi|gap doi|lap lai","vong|loop","noi|doan|thoi luong|phan"),
    idea("phan hoi|nhan xet","nguoi nghe|nguoi nhan|khach|ban be","bao|noi|gop y|nhan xet","sua|vi sao|nguyen nhan|tang|giam"),
    idea("nguoi nghe|diem su dung","tham gia|vao sai|hat theo|hat cung|cong chung","nguoi nghe|khan gia|su kien"),
    idea("yeu cau doi|gia han","sua|chinh|doi","duong gui|anh huong|phu thuoc|ngoai pham vi","lead|be|vang"),
    idea("brief|dinh huong","nguoi hat|ca si|nghe thu","quyet dinh|duyet|xung dot|thoa thuan"),
    idea("vuot pham vi|thay doi tong","dich|chuyen|doi","tep|xuat|stem|ban giao","be|giong|phim|tong"),
    idea("case study|bao cao","nhom|cong|tac gia|dong gop","quyet dinh|lua chon|khac biet|viet|trinh bay"),
    idea("ep|portfolio","hai bai|nhieu bai|nhom bai|album|ep","noi|thong nhat|xuyen suot|chung|dong nhat"),
    idea("dieu huong|dau ra","routing|audio output|dau ra","loa|tai nghe|output|asio"),
    idea("dao cuc|pha","polarity|phase|triet tieu|dao cuc|nguoc pha"),
    idea("nhun|swing","swing|shuffle|do nhun","kenh|buoc|step|groove"),
    idea("be tren|dan be","voice leading|voicing|dan be|xep be","not|hop am|noi|cao"),
    idea("giai dieu|cau hat","topline|melody|melodic","moc|not|hat|pitch"),
    idea("phan hoi|kiem tra","abx|blind|nghe mu|nghe giau ten"),
)


def concepts(text: str) -> set[int]:
    words=fold(HOMOGRAPHS.sub(" ",text)).replace("-"," ")
    return {i for i,c in enumerate(VOCAB) if all(p.search(words) for p in c.cues)}


def labels(title: str) -> set[int]:
    words=fold(title).replace("-"," ")
    return {i for i,c in enumerate(VOCAB) if c.title.search(words)}
