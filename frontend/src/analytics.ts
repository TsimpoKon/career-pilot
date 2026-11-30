export function offerRate(items: {status:string}[]):number {
 return items.length ? Math.round(items.filter(i=>i.status==="Offer").length/items.length*100):0;
}
export function filterApplications<T extends {company:string;position:string;status:string}>(items:T[],query:string,status:string):T[]{
 const term=query.trim().toLowerCase();
 return items.filter(i=>(status==="All"||i.status===status)&&(i.company+" "+i.position).toLowerCase().includes(term));
}
