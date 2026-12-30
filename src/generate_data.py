"""Generate a reproducible synthetic retail dataset, intentionally dirty.

Standard library only. Raw fields are TEXT to preserve source-system inconsistencies.
No real customer data is used. Do not use this dataset for business decisions.
"""
import argparse
import csv
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

START = date(2025, 1, 1)
END = date(2026, 12, 29)
DAYS = (END - START).days + 1
REGIONS = {
    "Lisboa": ["Lisboa", "Sintra", "Amadora", "Cascais"],
    "Setúbal": ["Setúbal", "Almada", "Montijo", "Alcácer do Sal"],
    "Porto": ["Porto", "Gaia", "Matosinhos", "Maia"],
    "Centro": ["Coimbra", "Aveiro", "Leiria", "Viseu"],
    "Alentejo": ["Évora", "Beja", "Grândola", "Sines"],
    "Algarve": ["Faro", "Portimão", "Lagos", "Loulé"],
    "Norte": ["Braga", "Guimarães", "Viana do Castelo", "Vila Real"],
}
CATEGORIES = ["Produce", "Dairy", "Bakery", "Meat", "Fish", "Frozen", "Beverages", "Household", "Pantry", "Personal Care"]
PRODUCT_NAMES = [
    ["Apples", "Pears", "Bananas", "Tomatoes", "Potatoes"],
    ["Milk", "Yogurt", "Cheese", "Butter", "Cream"],
    ["Bread", "Rolls", "Croissant", "Crackers", "Toast"],
    ["Chicken", "Beef", "Pork", "Turkey", "Sausage"],
    ["Salmon", "Cod", "Tuna", "Sardines", "Hake"],
    ["Peas", "Pizza", "Ice cream", "Spinach", "Fries"],
    ["Water", "Juice", "Tea", "Coffee", "Soda"],
    ["Detergent", "Soap", "Kitchen towels", "Sponges", "Cleaner"],
    ["Rice", "Pasta", "Flour", "Beans", "Olive oil"],
    ["Shampoo", "Toothpaste", "Body wash", "Lotion", "Deodorant"],
]
SCHEMA = {
    "raw_stores": "store_id,store_name,city,region,opening_date,status",
    "raw_suppliers": "supplier_id,supplier_name,country,email,status",
    "raw_products": "product_id,sku,product_name,category,supplier_id,unit_cost,list_price,currency,status",
    "raw_customers": "customer_id,first_name,last_name,email,postal_code,signup_date,loyalty_status",
    "raw_sales": "sale_id,line_no,store_id,product_id,customer_id,sale_timestamp,quantity,unit_price,discount_amount,line_total,currency,payment_method,transaction_type,source_system,batch_id",
    "raw_stock": "snapshot_date,store_id,product_id,on_hand,reorder_level,source_system",
    "raw_store_calendar": "business_date,store_id,planned_status",
    "raw_ingestion_log": "batch_id,business_date,store_id,status,expected_rows,received_rows,error_message",
    "raw_pos_daily_totals": "business_date,store_id,reported_transactions,reported_net_sales,currency",
}

def code(prefix, i):
    return f"{prefix}{i:06d}"

def money(cents):
    return f"{cents / 100:.2f}"

def mutate(row, rng, alternatives, rate=0.015):
    row = list(row)
    if rng.random() < rate:
        idx, values = rng.choice(alternatives)
        row[idx] = rng.choice(values(row[idx]) if callable(values) else values)
    return tuple(row)

def insert_rows(conn, table, rows):
    columns = SCHEMA[table].split(",")
    sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join('?' for _ in columns)})"
    buffer = []
    count = 0
    for row in rows:
        buffer.append(row)
        if len(buffer) >= 5000:
            conn.executemany(sql, buffer)
            count += len(buffer)
            buffer.clear()
    if buffer:
        conn.executemany(sql, buffer)
        count += len(buffer)
    return count

def generate(path, sale_lines, seed, overwrite=False, csv_dir=None):
    if sale_lines < 1000:
        raise ValueError("Use at least 1,000 sale lines.")
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} exists. Choose another path or pass --overwrite intentionally.")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    if temp.exists():
        raise FileExistsError(f"Temporary file exists: {temp}")
    rng = random.Random(seed)
    conn = sqlite3.connect(temp)
    try:
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("PRAGMA synchronous=NORMAL")
        for table, columns in SCHEMA.items():
            conn.execute(f"CREATE TABLE {table} (raw_row_id INTEGER PRIMARY KEY, " + ", ".join(f"{c} TEXT" for c in columns.split(",")) + ")")
        counts = {}
        stores = []
        for i in range(1,151):
            region = list(REGIONS)[(i-1)%len(REGIONS)]
            city = rng.choice(REGIONS[region])
            stores.append((code("ST",i), f"Market {city} {i:03d}", city, region, "2023-01-01", "ACTIVE"))
        store_rows = [mutate(row, rng, [(3, lambda x:[x.lower(),f" {x} "]),(5,["active","Active",""])], .10) for row in stores]
        store_rows += [stores[4], (stores[8][0], stores[8][1], stores[8][2], "UNKNOWN", "2023-01-01", "ACTIVE")]
        counts["raw_stores"] = insert_rows(conn,"raw_stores",store_rows)

        suppliers = [(code("SUP",i), f"Synthetic Supplier {i:03d}", rng.choice(["PT","PT","PT","ES","FR"]), f"supplier{i}@example.invalid", "ACTIVE") for i in range(1,201)]
        counts["raw_suppliers"] = insert_rows(conn,"raw_suppliers", (mutate(r,rng,[(2,["Portugal","pt",""]),(3,[None,"bad-email"]),(4,["active",""])],.06) for r in suppliers))

        products = []
        prices = {}
        for i in range(1,5001):
            cat_index = (i-1)%len(CATEGORIES)
            pid = code("PR",i)
            cost = rng.randint(40,1800)
            price = int(cost * rng.uniform(1.15,1.95))
            prices[pid] = price
            products.append((pid,f"SKU{i:07d}",f"{rng.choice(PRODUCT_NAMES[cat_index])} – {i:04d}",CATEGORIES[cat_index],code("SUP",rng.randint(1,200)),money(cost),money(price),"EUR","ACTIVE"))
        product_rows = [mutate(r,rng,[(0,lambda x:[x.lower(),f" {x} "]),(3,lambda x:[x.lower(),f" {x} ","",None]),(4,["SUP999999",None]),(5,["-2.00","N/A",None]),(6,lambda x:[x.replace(".",","), "FREE", "-1.50"]),(7,["eur","€",None])],.04) for r in products]
        product_rows += [products[i] for i in range(0,100,10)]
        counts["raw_products"] = insert_rows(conn,"raw_products",product_rows)

        first = ["Alex","Sofia","Rui","Inês","Tiago","Leonor","Maria","João","Beatriz","Tomás"]
        last = ["Silva","Costa","Santos","Pereira","Oliveira","Almeida","Fernandes","Martins","Rocha","Lopes"]
        def customer_rows():
            for i in range(1,50001):
                row=(code("CU",i),rng.choice(first),rng.choice(last),f"customer{i}@example.invalid",f"{rng.randint(1000,9999)}-{rng.randint(100,999)}",(START-timedelta(days=rng.randint(0,1000))).isoformat(),rng.choice(["STANDARD","GOLD","NONE"]))
                yield mutate(row,rng,[(0,lambda x:[x.lower(),f" {x} "]),(3,[None,"invalid-email",""]),(4,["123","-",""]),(5,["31/02/2025","",None]),(6,["gold","unknown",""])],.025)
                if i%5000==0: yield row
        counts["raw_customers"] = insert_rows(conn,"raw_customers",customer_rows())

        closed = set(range(1,5))
        missing_batch = set(range(5,9))
        malformed_store = set(range(9,13))
        # Control-plane metadata tracks original POS events independently of raw ingestion.
        stats = {}  # date, store -> [original lines, transactions, signed amount, received rows]
        last_day_floor = min(sale_lines//6, 1500)
        first_day_stores = iter(range(5,151))
        sales_count = 0
        order_no = 0
        def sales():
            nonlocal sales_count,order_no
            while sales_count < sale_lines:
                order_no += 1
                mandatory_store = next(first_day_stores, None)
                if mandatory_store is not None or sales_count < last_day_floor:
                    d = END
                else:
                    d = START + timedelta(days=rng.randrange(DAYS-1))
                si = mandatory_store if mandatory_store is not None else rng.randint(1,150)
                if d == END and si in closed:
                    continue
                sid = code("ST",si)
                ds = d.isoformat()
                stats_key = (ds,sid)
                bucket = stats.setdefault(stats_key,[0,0,0,0])
                bucket[1]+=1
                purchase = rng.random() >= .025
                tx_type = "SALE" if purchase else "RETURN"
                cid = code("CU",rng.randint(1,50000)) if rng.random()<.78 else None
                timestamp = f"{ds} {rng.randint(8,21):02d}:{rng.randint(0,59):02d}:{rng.randint(0,59):02d}"
                method = rng.choice(["CARD","CASH","MB WAY"])
                terminal = rng.choice(["POS_V1","POS_V2","POS_V3"])
                batch=f"{ds}-{sid}"
                receipt_lines = 1 if mandatory_store is not None else rng.randint(1,7)
                for lineno in range(1,receipt_lines+1):
                    if sales_count >= sale_lines: break
                    pid=code("PR",rng.randint(1,5000))
                    qty=rng.randint(1,4)*(1 if purchase else -1)
                    price=prices[pid]
                    disc=rng.randint(0,price//4) if purchase and rng.random()<.15 else 0
                    total=qty*price-disc
                    row=(code("TX",order_no),str(lineno),sid,pid,cid,timestamp,str(qty),money(price),money(disc),money(total),"EUR",method,tx_type,terminal,batch)
                    bucket[0]+=1
                    bucket[2]+=total
                    sales_count+=1
                    if d==END and si in missing_batch:
                        continue
                    if d==END and si in malformed_store:
                        row=list(row)
                        row[2]=f"LEGACY-{si:03d}"
                        row=tuple(row)
                    row=mutate(row,rng,[
                        (0,[None,"","TX_INVALID"]),
                        (1,["0",None,"x"]),
                        (2,lambda x:[x.lower(),f" {x} ","ST999999",None]),
                        (3,lambda x:[x.lower(),f" {x} ","PR999999",None]),
                        (4,["CU999999","UNKNOWN",None]),
                        (5,lambda x:[x[8:10]+"/"+x[5:7]+"/"+x[:4]+x[10:],"2026-02-30 12:00:00",None,"2027-01-01 09:00:00"]),
                        (6,["0","9999","two",None]),
                        (7,lambda x:[x.replace(".",","),"-3.50","N/A",None]),
                        (8,["-1.00","999.00",None]),
                        (9,["0.00","9999.99",None]),
                        (10,["€","eur","USD",None]),
                        (11,["card"," cash ","OTHER",None]),
                        (12,["sale","RETURNED","",None]),
                        (14,[None,"UNKNOWN_BATCH"]),
                    ],0 if mandatory_store is not None else .035)
                    yield row
                    bucket[3]+=1
                    if rng.random()<.006:
                        yield row
                        bucket[3]+=1
        counts["raw_sales"] = insert_rows(conn,"raw_sales",sales())

        def operational_rows(which):
            for idx in range(DAYS):
                d = START+timedelta(days=idx)
                ds = d.isoformat()
                for si in range(1,151):
                    sid=code("ST",si)
                    a,b,c,e=stats.get((ds,sid),(0,0,0,0))
                    is_closed=(d==END and si in closed)
                    if which=="calendar":
                        yield (ds,sid,"CLOSED" if is_closed else "OPEN")
                    elif which=="ingestion":
                        failed=(d==END and si in missing_batch)
                        status="FAILED" if failed else ("SKIPPED" if is_closed else "SUCCESS")
                        yield (f"{ds}-{sid}",ds,sid,status,str(a),str(e),"File not received" if failed else None)
                    else:
                        yield (ds,sid,str(b),money(c),"EUR")
        for table,which in [("raw_store_calendar","calendar"),("raw_ingestion_log","ingestion"),("raw_pos_daily_totals","pos")]:
            counts[table]=insert_rows(conn,table,operational_rows(which))

        def stock_rows():
            for i in range(1,1501):
                for day_offset in (0,1,7):
                    idx=rng.randint(1,150); pid=code("PR",rng.randint(1,5000))
                    r=((END-timedelta(days=day_offset)).isoformat(),code("ST",idx),pid,str(rng.randint(0,200)),str(rng.randint(5,30)),"WMS")
                    yield mutate(r,rng,[(2,["PR999999",None]),(3,["-30","zero",None]),(4,["-10","",None])],.045)
                    if i%150==0: yield r
        counts["raw_stock"]=insert_rows(conn,"raw_stock",stock_rows())
        conn.commit()
        assert conn.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        if csv_dir is not None:
            csv_dir.mkdir(parents=True,exist_ok=True)
            for table in SCHEMA:
                with (csv_dir/f"{table}.csv").open("w",encoding="utf-8",newline="") as out:
                    writer=csv.writer(out)
                    cur=conn.execute(f"SELECT * FROM {table}")
                    writer.writerow([col[0] for col in cur.description])
                    writer.writerows(cur)
    except BaseException:
        conn.close()
        temp.unlink(missing_ok=True)
        raise
    else:
        conn.close()
        temp.replace(path)
    return counts

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("data/retail_dirty.sqlite"))
    parser.add_argument("--sales-lines",type=int,default=1_000_000,help="Number of POS lines before ingestion anomalies.")
    parser.add_argument("--seed",type=int,default=20261230)
    parser.add_argument("--overwrite",action="store_true")
    parser.add_argument("--csv-dir",type=Path,help="Optional CSV exports for PostgreSQL or other tools.")
    args=parser.parse_args()
    counts=generate(args.output,args.sales_lines,args.seed,args.overwrite,args.csv_dir)
    print(f"Database: {args.output}")
    for table,n in counts.items(): print(f"{table:28s} {n:>10,}")
if __name__=="__main__":
    main()
