import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
const base=path.resolve('analysis/v24_work');
const [changes,terms,added]=JSON.parse(await fs.readFile(path.join(base,'gloss.json'),'utf8'));
const book=Workbook.create();
function sheet(name,title,subtitle,headers,rows,widths,last,tableName){
 const ws=book.worksheets.add(name); ws.showGridLines=false;
 const row0=5, bottom=row0+rows.length;
 const top=ws.getRange('A1:'+last+'1');top.merge();top.values=[[title]];top.format.fill='#163850';top.format.font={name:'Calibri',size:18,bold:true,color:'#FFFFFF'};top.format.rowHeight=37;
 const sub=ws.getRange('A2:'+last+'2');sub.merge();sub.values=[[subtitle]];sub.format.font={name:'Calibri',size:11,color:'#23435A'};sub.format.fill='#EAF4F1';sub.format.rowHeight=31;sub.format.wrapText=true;
 ws.getRange('A5:'+last+bottom).values=[headers,...rows];const t=ws.tables.add('A5:'+last+bottom,true,tableName);t.style='TableStyleMedium2';
 let data=ws.getRange('A6:'+last+bottom);data.format.font={name:'Calibri',size:11,color:'#193044'};data.format.verticalAlignment='center';data.format.wrapText=true;data.format.rowHeight=name==='Contributor terms'?47:33;
 ws.getRange('A5:'+last+'5').format.rowHeight=30;
 for(let i=0;i<widths.length;i++){let col=String.fromCharCode(65+i);ws.getRange(col+'1:'+col+bottom).format.columnWidthPx=widths[i];}
 ws.freezePanes.freezeRows(5);
 return ws;
}
const rel=sheet('Release changes','Sword World SFC 2  |  English glossary, v0.24','The patch adopts eight spellings across 134 distinct game records. One record may contain more than one name.',['Japanese','Previous patch','v0.24 spelling','Records','Example IDs','Where it appears'],changes,[144,150,158,90,218,284],'F','ReleaseTerms');
const mapURL='https://static.wikia.nocookie.net/recordoflodosswar/images/1/19/Sword_World_SFC_audio_drama_2_CD_booklet_%28map%29.jpg/revision/latest?cb=20230303101800';
const sources=[['Cartography','Sword World audio drama II, CD booklet map (Fujimi Shobo credit).',mapURL],['Pharis','Ryo Mizuno, The Grey Witch, Seven Seas digital edition (2018), PT29.','https://books.google.com/books?id=uaxuDwAAQBAJ&pg=PT29&dq=Pharis&hl=en'],['Phalaris','The Grey Witch, PT23.','https://books.google.com/books?id=uaxuDwAAQBAJ&pg=PT23&dq=Phalaris&hl=en'],['Rahda','The Grey Witch, PT43.','https://books.google.com/books?id=uaxuDwAAQBAJ&pg=PT43&dq=Rahda&hl=en']];
rel.getRange('A16:F16').merge();rel.getRange('A16').values=[['Published spellings and game sources']];rel.getRange('A16:F16').format.fill='#163850';rel.getRange('A16:F16').format.font={bold:true,color:'#FFFFFF',size:12};rel.getRange('A16:F16').format.rowHeight=26;
for(let i=0;i<sources.length;i++){const n=17+i;const [label,cite,url]=sources[i];rel.getRange('A'+n).values=[[label]];rel.getRange('B'+n+':D'+n).merge();rel.getRange('B'+n).values=[[cite]];rel.getRange('E'+n+':F'+n).merge();rel.getRange('E'+n).values=[[url]];rel.getRange('A'+n+':F'+n).format.wrapText=true;rel.getRange('A'+n+':F'+n).format.rowHeight=i===0?56:34;}
for(const [n,line] of [[22,'Game evidence comes from the Japanese Rev 1 text and the decoded English v0.24 ROM. IDs identify text records in the project catalog.'],[23,'Contributor terms retains all 94 submitted rows. A blank game form means the review could not confirm that form in the extracted script.'],[24,'Game additions contains 123 suggested entries with source IDs. Alias rows and named locations may refer to the same person or place. Includes story spoilers.']]){let rg=rel.getRange('A'+n+':F'+n);rg.merge();rel.getRange('A'+n).values=[[line]];rg.format.wrapText=true;rg.format.rowHeight=29;}
sheet('Contributor terms','Contributor glossary  |  Game concordance','The submitted spellings are quoted alongside the forms found in the game. A source request asks for the edition, page, credit or map used for the English spelling.',['Original row','Submitted JP','Submitted English','Game JP','Game English v0.24','Review outcome','Game record IDs','Editorial note'],terms,[140,160,200,170,210,165,230,363],'H','ContributorTerms');
sheet('Game additions','Game glossary  |  Proposed additions','Verified against the Japanese game text and English ROM. These are project spellings unless a published spelling is identified in Release changes.',['Category','Japanese','English v0.24','Game record ID','Context or alias'],added,[196,248,260,139,415],'E','GameAdditions');
book.recalculate();
for(const [name,last] of [['Release changes','F'],['Contributor terms','H'],['Game additions','E']]){
 const p=await book.render({sheetName:name,range:'A1:'+last+'9',scale:0.83,format:'png'});await fs.writeFile(path.join(base,name+'.png'),new Uint8Array(await p.arrayBuffer()));
}
const output=await SpreadsheetFile.exportXlsx(book);
await output.save(path.resolve('glossary/Sword-World-SFC2-Glossary-v0.24.xlsx'));
