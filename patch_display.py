"""美化结果区显示：reuse_pairs 的签名对压成单行。"""
from pathlib import Path

page = Path("app/web/templates/index.html")
h = page.read_text(encoding="utf-8")

old_line = "        resultEl.textContent = JSON.stringify(data, null, 2);"
anchor = "    async function call(path, body) {"

if "function formatResult" in h:
    print("already patched")
else:
    assert old_line in h, "找不到结果显示行"
    assert anchor in h, "找不到 call 函数锚点"
    h = h.replace(old_line, "        resultEl.textContent = formatResult(data);")
    fmt = r'''    function formatResult(data) {
      if (data && Array.isArray(data.reuse_pairs) && typeof data.count === 'number') {
        const pairs = data.reuse_pairs.map(p => '[' + p.join(', ') + ']').join(', ');
        return '{\n  "count": ' + data.count + ',\n  "reuse_pairs": [' + pairs + ']\n}';
      }
      return JSON.stringify(data, null, 2);
    }

'''
    h = h.replace(anchor, fmt + anchor)
    page.write_text(h, encoding="utf-8")
    print("patched:", page)
