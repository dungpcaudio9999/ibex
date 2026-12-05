# Ibex HAS / MAS

- `Ibex_HAS.docx`: Hardware Architecture Specification cho `ibex_top`.
- `Ibex_MAS.docx`: Micro-Architecture Specification cho từng module.
- `diagrams/*.drawio`: sơ đồ mở/chỉnh sửa được bằng draw.io. `*.png`/`*.svg` là bản render.
- `src/*.md`: nguồn Markdown. `{{PORTS:file:module}}` được thay bằng bảng port trích từ `rtl/`.

Build lại:

```bash
python3 doc_has_mas/tools/make_diagrams.py
node doc_has_mas/tools/render.js doc_has_mas/diagrams
python3 doc_has_mas/tools/build_docs.py
```
