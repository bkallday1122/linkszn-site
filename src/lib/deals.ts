import fs from 'node:fs';
import path from 'node:path';
export const deals = fs.readdirSync('deals').filter(f=>f.endsWith('.json')).map(f=>({...JSON.parse(fs.readFileSync(path.join('deals',f),'utf8')),slug:f.slice(0,-5)})).sort((a,b)=>(Date.parse(b.posted_at)-Date.parse(a.posted_at))||(Date.parse(b.checked_at??0)-Date.parse(a.checked_at??0)));
export {money,date,isAmazonSource,isUsefulPick,isWalmartSource,isTargetSource,sourceName,buyUrl,buyLabel,amazonHost,isValidAmazonAsin} from './dealMeta';
