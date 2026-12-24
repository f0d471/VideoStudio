function check(ok, message) {
  if (!ok) throw new Error(message);
}
const text = s => typeof s === 'string' && s.trim().length > 0;
function index(rows, label) {
  check(Array.isArray(rows), label + ' 应为数组');
  const map = new Map();
  for (const row of rows) {
    check(text(row?.id) && !map.has(row.id), label + ' 标识缺失或重复 ' + row?.id);
    map.set(row.id, row);
  }
  return map;
}
function refs(ids, map, where) {
  check(Array.isArray(ids), where + ' 缺少引用列表');
  for (const id of ids) check(map.has(id), where + ' 未定义 ' + id);
  return ids;
}

export {check, text, index, refs};
