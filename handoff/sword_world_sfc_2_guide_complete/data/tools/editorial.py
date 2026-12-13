from settings import *
from guide_content import CHAPTERS,DECISIONS
import collections,json,re
m=json.loads((OUT/'bundle.json').read_text('utf8'))
def write(path,body):path.write_text(body.rstrip()+'\n','utf8')
table_refs=collections.defaultdict(list);facts=["# Route evidence\n","Numbering and directions follow Take It!'s Japanese scenario chart. The record IDs point to the v0.23 readback. Each pair of alternative routes is presented separately. The two epilogues are documented in the script. Their exact flag triggers have not been tested end to end.\n"]
for n,(title,area,actions,refs) in enumerate(CHAPTERS,1):
    facts+=[f'## {n:02} · {title}\n',area+'\n']+[f'{i}. {s}' for i,s in enumerate(actions,1)]+['\nScript: '+refs+'.\n']
    for r in refs.split():table_refs[r.split('_')[0]].append((n,title,r))
    if n in DECISIONS:facts+=['Decision: '+DECISIONS[n][1]+'\n']
write(D/'facts_outline.md','\n'.join(facts))
# Link every table to its own complete digest and preserve source evidence for dialogue variants.
choices={c['id']:c['display_lines'] for c in json.loads((D/'choice.json').read_text('utf8'))}
for part in sorted((D/'script').glob('part*.md')):
    out=['# Reading notes · '+part.stem+'\n',f'Full English records: [same part](../script/{part.name}). Source IDs are stable across the two files. Voice-control variants share one event. A menu shows offered choices but does not establish its downstream flag.\n']
    for section in part.read_text('utf8').split('## ')[1:]:
        key,_,text=section.partition('\n');lines=[s for s in text.splitlines() if s]
        out.append(f'## {key}\n')
        if key in table_refs:
            rows=collections.defaultdict(list)
            for n,title,r in table_refs[key]:rows[(n,title)].append(r)
            for (n,title),rs in rows.items():out.append(f'- Route {n:02}, {title}. Evidence: '+', '.join(rs)+'.')
        for line in lines:
            rid,_,s=line.partition(' ')
            if rid in choices:out.append('- Menu '+rid+' — '+' / '.join(choices[rid]))
            elif re.search(r'\b(obtained|received|recovered|abandon his mission|Order of the Wheel|returned the|handed the|will join|left the party|joins the party|joined the party)\b',s,re.I) and len(s)<300:
                out.append('- Event record '+rid+' — '+s)
        if key not in table_refs and len(lines):
            entry=next((s for s in lines if len(s.split(' ',1)[-1])>20 and '[' not in s and len(s)<250),lines[0])
            out.append('- Table locator: '+entry)
        out.append('')
    write(D/'notes'/part.name,'\n'.join(out))
pageguide=["# Đăng guide lên WordPress\n",
"1. Trong Media Library, tải năm ảnh PNG từ thư mục 1_guide/og và bảy ảnh từ 2_patch_post/media. Xem File URL sau khi tải. Prefix dự kiến là /wp-content/uploads/2026/11/. Nếu WordPress chọn tháng khác, chỉnh prefix trong bài patch và hub-card hoặc dùng importer để ánh xạ tên tệp. Kiểm tra riêng data-img của thẻ Guides. Khi thay đúng ảnh cũ, có thể dùng Enable Media Replace nếu site đã cài.",
"2. Trang Guides hiện có ID 228. Khi nhập thủ công, chèn riêng hub-card.html trong phần tử .gth-grid của trang. Khi dùng importer có hỗ trợ guides_hub, kiểm tra thẻ đã được thêm trước khi dán. Trang 0-guides trong preview chỉ dùng để xem thẻ mới.",
"3. Tạo hub dưới Guides. Tạo bốn trang con dưới hub theo thứ tự dưới đây. Dán nguyên HTML vào Custom HTML. Với Walkthrough và các trang có script data-js, dùng Code editor bằng tài khoản được phép lưu script. Giữ thanh tìm kiếm, phần tử bao ngoài và script cùng một khối.",
"4. Trong Rank Math, đặt tiêu đề, mô tả, từ khóa và ảnh social theo từng trang. Dùng thiết lập breadcrumb của site. Nếu bố cục đã tự chèn breadcrumb, dùng sẵn bố cục đó. Khi cần đặt thủ công, dùng shortcode [rank_math_breadcrumb] ở ngoài khối HTML.",
"5. Kiểm tra trên điện thoại. Ở Walkthrough, tìm Earthcleaver, nhấn Enter rồi Next match. Đánh dấu lựa chọn ở kịch bản 16, tải lại và mở Choices and Missables để đối chiếu. Kiểm tra nút tải mở đúng BPS v0.23.\n"]
for p in m['pages']:
    seo=p['seo'];pageguide += [f"## {p['title']}\n",f"- File: {p['html']}",f"- Parent: {'Guides (228)' if p['key']=='hub' else GAME}. Slug: {p['slug']}",f"- URL: {url(p['key'])}",f"- SEO title: {seo['title']}",f"- Meta description: {seo['description']}",f"- Focus keyword: {seo['keywords'][0]}",f"- Social image: {seo['og_image']}\n"]
write(G/'HUONG_DAN_DANG_BAI.md','\n\n'.join(pageguide))
post=m['post']
write(P/'HUONG_DAN_DANG_POST.md',f"""# Đăng bài patch v0.23

1. Với importer hỗ trợ gt-bundle/1, chọn ZIP guide ở thư mục bàn giao. Mở xem trước manifest, đối chiếu đường dẫn bài và hub trước khi bấm nhập trên site. Trường thông báo để chế độ later giống mẫu. Cấu hình Drive, shortener và trang Support do chủ site quản lý.
2. Nếu đăng thủ công, tải 7 ảnh PNG trong media và gán file {PATCHZIP} vào trường patch của plugin. Hai nút dùng [patch_url], [patch_label], [patch_sub] và [patch_attrs]. Mở trang ở chế độ khách để kiểm tra luồng tải.
3. Trong Posts, tạo bài với slug {post['slug']}. Chọn chuyên mục bản dịch SNES hiện có khi đăng thủ công. Manifest để categories trống như mẫu, kiểm tra permalink cuối là {PATCH}. Nếu site dùng permalink khác, cập nhật href từ hub và các guide.
4. Dán post.html vào Code editor hoặc Custom HTML. Giữ shortcode điều kiện cho khách và donator. Thiết lập Rank Math và ảnh đại diện như bên dưới. Xem thử bố cục desktop và mobile để đảm bảo ảnh không bị cắt.
5. Tải lại ZIP từ nút tải sau khi đăng. ZIP gồm đúng README.txt và {BPS}. SHA-1 BPS e54b404bad9aa0788a09b60143bd69b74e36b44f. ROM Nhật CRC32 CB148365, ROM sau vá CRC32 473A7DA3.

| Trường | Giá trị |
|---|---|
| Tiêu đề | {post['title']} |
| Excerpt | {post['excerpt']} |
| Tags | {', '.join(post['tags'])} |
| Featured | {post['featured']['file']} |
| Alt | {post['featured']['alt']} |
| Rank Math title | {post['seo']['title']} |
| Description | {post['seo']['description']} |
| Keywords | {', '.join(post['seo']['keywords'])} |
| Open Graph | {post['seo']['og_image']} |

Ảnh đại diện và các thẻ OG giữ bố cục xanh – vàng của Oni. Sáu ảnh gallery là hình game thật từ v0.23, phóng 2×. Ảnh Battle Mode là menu chọn cách hiển thị chiến đấu.""")
