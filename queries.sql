-- SQLite
with portugal as (select code from country where country like "Portugal"),
     regions as (select regionid from region where code in portugal)
select * from wine where regionid in regions
;