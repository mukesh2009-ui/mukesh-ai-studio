import os,re,io
class DocumentStore:
 def __init__(self,folder): self.folder=folder; os.makedirs(folder,exist_ok=True)
 def add_file(self,name,data):
  name=os.path.basename(name)
  try:
   if name.lower().endswith((".txt",".md")): text=data.decode("utf-8",errors="ignore")
   elif name.lower().endswith(".pdf"):
    import fitz
    text="\n".join(p.get_text() for p in fitz.open(stream=data,filetype="pdf"))
   elif name.lower().endswith(".docx"):
    from docx import Document
    text="\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
   else:return False
   open(os.path.join(self.folder,name+".txt"),"w",encoding="utf-8").write(text); return True
  except Exception:return False
 def search(self,q,limit=4):
  terms=set(re.findall(r"\w+",q.lower())); chunks=[]
  for fn in os.listdir(self.folder):
   if fn.endswith(".txt"):
    text=open(os.path.join(self.folder,fn),encoding="utf-8",errors="ignore").read()
    for i in range(0,len(text),900):
     ch=text[i:i+900]; score=sum(t in ch.lower() for t in terms)
     if score: chunks.append((score,fn,ch))
  chunks.sort(reverse=True)
  return "\n\n".join(f"[{f}] {c}" for _,f,c in chunks[:limit]) or "No relevant local excerpts."
 def list_files(self):return [x[:-4] for x in os.listdir(self.folder) if x.endswith(".txt")]
