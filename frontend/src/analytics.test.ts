import {describe,it,expect} from "vitest";
import {offerRate,filterApplications} from "./analytics";
const items=[{company:"Acme",position:"Developer",status:"Offer"},{company:"Beta",position:"Designer",status:"Applied"}];
describe("analytics",()=>{
 it("handles empty data",()=>expect(offerRate([])).toBe(0));
 it("calculates offer rate",()=>expect(offerRate(items)).toBe(50));
 it("combines case-insensitive search and status",()=>expect(filterApplications(items," ACME ","Offer")).toEqual([items[0]]));
 it("returns no mismatched results",()=>expect(filterApplications(items,"Acme","Applied")).toEqual([]));
});
