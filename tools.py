import ast,operator,datetime
from duckduckgo_search import DDGS
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow,ast.Mod:operator.mod,ast.USub:operator.neg,ast.UAdd:operator.pos}
def calculator(expr):
 def ev(n):
  if isinstance(n,ast.Expression): return ev(n.body)
  if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return n.value
  if isinstance(n,ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.left),ev(n.right))
  if isinstance(n,ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.operand))
  raise ValueError("Only basic arithmetic is allowed")
 try: return str(ev(ast.parse(expr,mode="eval")))
 except Exception as e: return "Calculator error: "+str(e)
def current_datetime(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
def web_search(q):
 try:
  with DDGS() as d: rows=list(d.text(q,max_results=5))
  return "\n".join(f"- {x.get('title','')}: {x.get('body','')} {x.get('href','')}" for x in rows) or "No results"
 except Exception as e: return "Search unavailable: "+str(e)
