select code, country from country order by country;
select winename, ABV from wine where abv >= 14 and abv <= 15 and type="Red" order by abv desc, winename;
with portugal as (select code from country where country like "Portugal"),
regions as (select regionid from region where code in portugal)
select winename, wineryname, regionname, abv from wine a join winery b join region c on a.WineryID = b.WineryID and a.RegionID = c.regionid where a.regionid in regions
order by regionname, winename
;

with table1 as (select wineid from "WINE-GRAPE" where Grapes like "Cabernet Sauvignon"),
table2 as (select wineid from "WINE-HARMONIZATION" where Harmonize like "Beef")
select a.winename, b.WineryName from wine a join winery b on a.WineryID=b.WineryID where a.wineid in table1 and a.WineID in table2
order by a.winename, b.wineryname

;


select c.country, count(a.WineID) as NUM_VINHOS, avg(a.ABV) as ABV_MEDIO from wine a join region b join country c on a.RegionID=b.RegionID and b.code=c.code group by c.code, c.Country
having NUM_VINHOS >= 20;

select b.Grapes, count(a.WineID) as NUM_VINHOS, avg(a.ABV) as AVG_ABV from wine a join "WINE-GRAPE" b on a.wineid = b.WineID group by b.Grapes
having NUM_VINHOS >= 20
;

with table1 as (select b.code from wine a join region b on a.RegionID=b.regionid where a.type like "Sparkling")
select country from country where code not in table1;

with table1 as (select b.wineryid, b.wineryname, count(a.wineid) as NUM_VINHOS from wine a join winery b on a.wineryid = b.wineryid group by b.wineryid),

table2 as (select avg(NUM_VINHOS) as AVG from table1)

select wineryid, wineryname, NUM_VINHOS from table1 join table2 where NUM_VINHOS > AVG
;


with table1 as (select wineid from "WINE-HARMONIZATION" where Harmonize like "Beef"),

table2 as (select wineid from "WINE-HARMONIZATION" where Harmonize like "Lamb"),

table3 as (select wineid from "WINE-HARMONIZATION" where Harmonize like "Poultry")

select a.winename, b.wineryname from wine a join winery b on a.WineryID = b.WineryID where a.wineid in table1 and a.wineid in table2 and a.wineid in table3;


with table1 as (select a.wineid, a.wineryid, b.code from wine a join region b on a.regionid = b.regionid),
table2 as (select a.wineid as WINE1, b.wineid as WINE2 from table1 a cross join table1 b where a.wineid <> b.wineid and a.wineryid <> b.wineryid and a.code = b.code),
table3 as (select a.WineID as WINE1, b.wineid as WINE2, count(*) as NUM from 
"WINE-HARMONIZATION" a cross join "WINE-HARMONIZATION" b where a.Harmonize = b.Harmonize group by a.WineID, b.WineID
),
table4 as (select a.wineid, count(*) as CONTADOR from wine  a join "WINE-HARMONIZATION" b on a.wineid=b.wineid group by a.wineid),
table5 as (select WINE1, WINE2 from table3 a join table4 b join table4 c on a.wine1 = b.wineid and a.wine2 = c.wineid where a.NUM = b.CONTADOR and a.NUM=c.CONTADOR )
,
table6 as (select a.WineID as WINE1, b.wineid as WINE2, count(*) as NUM from 
"WINE-GRAPE" a cross join "WINE-GRAPE" b where a.Grapes = b.Grapes group by a.WineID, b.WineID
),
table7 as (select a.wineid, count(*) as CONTADOR from wine  a join "WINE-GRAPE" b on a.wineid=b.wineid group by a.wineid),
table8 as (select WINE1, WINE2 from table6 a join table7 b join table7 c on a.wine1 = b.wineid and a.wine2 = c.wineid where a.NUM = b.CONTADOR and a.NUM=c.CONTADOR )



select a.wineid as WINE1ID, a.winename as WINE1NAME, 
b.wineid as WINE2ID, b.winename as WINE2NAME from wine a cross join wine b where a.abv=b.abv and
a.Body=b.Body and a.type = b.type and a.Elaborate= b.Elaborate and a.acidity = b.acidity
and (a.wineid, b.wineid) in table5 and (a.wineid, b.wineid) in table8 and 
(a.wineid, b.wineid) in table2 and a.wineid < b.wineid

;

