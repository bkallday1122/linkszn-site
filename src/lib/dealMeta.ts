export const money=(n:number)=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}).format(n);
export const date=(s:string)=>new Intl.DateTimeFormat('en-US',{dateStyle:'medium',timeStyle:'short',timeZone:'America/New_York'}).format(new Date(s))+' ET';
export const isAmazonSource=(d:{source?:string})=>String(d.source||'').toLowerCase()==='amazon';
export const isUsefulPick=(d:{kind?:string})=>String(d.kind||'').toLowerCase()==='useful_pick';
export const isWalmartSource=(d:{source?:string})=>String(d.source||'').toLowerCase()==='walmart';
export const isTargetSource=(d:{source?:string})=>String(d.source||'').toLowerCase()==='target';
export const sourceName=(d:{source?:string})=>isAmazonSource(d)?'Amazon':isWalmartSource(d)?'Walmart':isTargetSource(d)?'Target':'Woot';
export const buyUrl=(d:{source?:string,source_url?:string,woot_url?:string})=>(isAmazonSource(d)||isWalmartSource(d)||isTargetSource(d))?d.source_url:d.woot_url;
export const buyLabel=(d:{source?:string})=>`Buy at ${sourceName(d)} ↗`;
export const amazonHost=(value?:string)=>{
  if(!value) return false;
  try{
    const host=new URL(value).hostname.replace(/^www\./,'').toLowerCase();
    return host==='amazon.com' || host.endsWith('.amazon.com');
  }catch{return false;}
};
export const AMAZON_ASIN_RE=/^[A-Z0-9]{10}$/;
export const isValidAmazonAsin=(value:unknown):value is string=>typeof value==='string' && AMAZON_ASIN_RE.test(value);
