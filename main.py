import random
from datetime import date, timedelta, datetime
from neo4j import GraphDatabase

URI = "neo4j://127.0.0.1:7687"
AUTH = ("neo4j", "cbdelab6")

def query1(session, date):
    return session.run("MATCH (li: Lineitem) "
                    "WHERE li.l_shipdate <= date($date) "
                    "RETURN li.l_returnflag AS l_returnflag, li.l_linestatus AS l_linestatus, "
                    "sum(li.l_quantity) AS sum_qty, "
                    "sum(li.l_extendedprice) AS sum_base_price, "
                    "sum(li.l_extendedprice * (1 - li.l_discount)) AS sum_disc_price, "
                    "sum(li.l_extendedprice * (1 - li.l_discount) * (1 + li.l_tax)) AS sum_charge, "
                    "avg(li.l_quantity) AS avg_qty, avg(li.l_extendedprice) AS avg_price, "
                    "avg(li.l_discount) AS avg_disc, count(*) AS count_order "
                    "ORDER BY l_returnflag, l_linestatus",
                    {"date": date})

# El ends with  solo verifica si termina con el sufijo dicho                    

def query2(session, size, type_, region):
    return session.run( "MATCH (p:Part) "
                    "WHERE p.p_size = $size AND p.p_type ENDS WITH $type "
                    "MATCH (p)<-[ps:SUPPLIES]-(s:Supplier)"
                    "-[:IN_NATION]->(n:Nation)-[:IN_REGION]->(r:Region {r_name: $region}) "
                    "WITH p, min(ps.ps_supplycost) AS mincost, collect({ps: ps, s: s, n: n}) AS rows "
                    "UNWIND rows AS row "
                    "WITH p, mincost, row "
                    "WHERE row.ps.ps_supplycost = mincost "
                    "RETURN row.s.s_acctbal AS s_acctbal, row.s.s_name AS s_name, "
                    "row.n.n_name AS n_name, p.p_partkey AS p_partkey, p.p_mfgr AS p_mfgr, "
                    "row.s.s_address AS s_address, row.s.s_phone AS s_phone, "
                    "row.s.s_comment AS s_comment "
                    "ORDER BY s_acctbal DESC, n_name, s_name, p_partkey",
                    {"size": size, "type": type_, "region": region}
    )

def query3(session, mkt_segment, date1, date2):
    return session.run("MATCH (c: Customer {c_mktsegment: $mkt_segment})<-[:PLACED_BY]-(o: Orders)"
                    "<-[:IN_ORDER]-(li: Lineitem) "
                    "WHERE o.o_orderdate < date($date1) AND li.l_shipdate > date($date2) "
                    "RETURN o.o_orderkey AS l_orderkey, "
                    "sum(li.l_extendedprice * (1 - li.l_discount)) AS revenue, "
                    "o.o_orderdate AS o_orderdate, o.o_shippriority AS o_shippriority "
                    "ORDER BY revenue DESC, o_orderdate",
                    {"mkt_segment": mkt_segment,
                     "date1": date1,
                     "date2": date2})


def query4(session, region, date):
    # La misma variable n obliga a que supplier y customer sean de la misma nacion
    return \
        session.run("MATCH (r: Region {r_name: $region})<-[:IN_REGION]-(n: Nation)"
                    "<-[:IN_NATION]-(s: Supplier)<-[:SUPPLIED_BY]-(li: Lineitem)"
                    "-[:IN_ORDER]->(o: Orders)-[:PLACED_BY]->(c: Customer)-[:IN_NATION]->(n) "
                    "WHERE o.o_orderdate >= date($date) "
                    "AND o.o_orderdate < date($date) + duration({years: 1}) "
                    "RETURN n.n_name AS n_name, "
                    "sum(li.l_extendedprice * (1 - li.l_discount)) AS revenue "
                    "ORDER BY revenue DESC",
                    {"region": region,
                     "date": date})

def create_indexes(session):
    session.run("CREATE RANGE INDEX idx_lineitem_shipdate IF NOT EXISTS FOR (li:Lineitem) ON (li.l_shipdate)")
    session.run("CREATE RANGE INDEX idx_part_size IF NOT EXISTS FOR (p:Part) ON (p.p_size)")
    session.run("CREATE TEXT INDEX idx_part_type IF NOT EXISTS FOR (p:Part) ON (p.p_type)")
    session.run("CREATE RANGE INDEX idx_customer_segment IF NOT EXISTS FOR (c:Customer) ON (c.c_mktsegment)")
    session.run("CREATE RANGE INDEX idx_orders_date IF NOT EXISTS FOR (o:Orders) ON (o.o_orderdate)")
    print("Índexs creats amb èxit!")

def populate_db(session):
    # Clear existing database
    print("Poblant la base de dades amb dades d'exemple...")
    random.seed(69)
    session.run("MATCH (n) DETACH DELETE n")

    # 1. Regions
    regions = [
        (1, "EUROPE"),
        (2, "AMERICA"),
        (3, "ASIA")
    ]
    for r_key, r_name in regions:
        session.run(
            "CREATE (:Region {r_regionkey: $r_key, r_name: $r_name})",
            r_key=r_key, r_name=r_name
        )

    # 2. Nations (linked to Regions)
    nations = [
        (1, "SPAIN", 1),
        (2, "FRANCE", 1),
        (3, "USA", 2),
        (4, "JAPAN", 3)
    ]
    for n_key, n_name, r_key in nations:
        session.run(
            """
            MATCH (r:Region {r_regionkey: $r_key})
            CREATE (n:Nation {n_nationkey: $n_key, n_name: $n_name})-[:IN_REGION]->(r)
            """,
            n_key=n_key, n_name=n_name, r_key=r_key
        )

    # 3. Suppliers (linked to Nations)
    for s_key in range(1, 11):
        n_key = random.choice([1, 2, 3, 4])
        session.run(
            """
            MATCH (n:Nation {n_nationkey: $n_key})
            CREATE (s:Supplier {
                s_suppkey: $s_key,
                s_name: $s_name,
                s_address: $s_address,
                s_phone: $s_phone,
                s_acctbal: $s_acctbal,
                s_comment: 'Sample supplier comment'
            })-[:IN_NATION]->(n)
            """,
            n_key=n_key,
            s_key=s_key,
            s_name=f"Supplier#{s_key}",
            s_address=f"Street {s_key}",
            s_phone=f"+34-600-000-{s_key:03d}",
            s_acctbal=round(random.uniform(1000.0, 9000.0), 2)
        )

    # 4. Customers (linked to Nations)
    segments = ["BUILDING", "AUTOMOBILE", "MACHINERY"]
    for c_key in range(1, 16):
        n_key = random.choice([1, 2, 3, 4])
        session.run(
            """
            MATCH (n:Nation {n_nationkey: $n_key})
            CREATE (c:Customer {
                c_custkey: $c_key,
                c_name: $c_name,
                c_mktsegment: $segment
            })-[:IN_NATION]->(n)
            """,
            n_key=n_key,
            c_key=c_key,
            c_name=f"Customer#{c_key}",
            segment=random.choice(segments)
        )

    # 5. Parts & SUPPLIES relationships (replaces PartSupp table to a relationship attribute)
    part_types = ["STANDARD BRASS", "SMALL BRASS", "ECONOMY STEEL"]
    for p_key in range(1, 11):
        session.run(
            """
            CREATE (:Part {
                p_partkey: $p_key,
                p_mfgr: $mfgr,
                p_type: $p_type,
                p_size: $p_size
            })
            """,
            p_key=p_key,
            mfgr=f"Manufacturer#{random.randint(1, 5)}",
            p_type=random.choice(part_types),
            p_size=random.choice([10, 15, 20])
        )

        # Link each part to 3 random suppliers directly via SUPPLIES
        chosen_suppliers = random.sample(range(1, 11), 3)
        for s_key in chosen_suppliers:
            session.run(
                """
                MATCH (p:Part {p_partkey: $p_key})
                MATCH (s:Supplier {s_suppkey: $s_key})
                CREATE (s)-[:SUPPLIES {
                    ps_supplycost: $cost,
                    ps_availqty: $qty
                }]->(p)
                """,
                p_key=p_key,
                s_key=s_key,
                cost=round(random.uniform(10.0, 500.0), 2),
                qty=random.randint(1, 100)
            )

    # 6. Orders & Lineitems
    base_date = date(1995, 1, 1)
    for o_key in range(1, 26):
        c_key = random.randint(1, 15)
        order_date = base_date + timedelta(days=random.randint(0, 365))

        session.run(
            """
            MATCH (c:Customer {c_custkey: $c_key})
            CREATE (o:Orders {
                o_orderkey: $o_key,
                o_orderdate: date($order_date),
                o_shippriority: $priority
            })-[:PLACED_BY]->(c)
            """,
            c_key=c_key,
            o_key=o_key,
            order_date=order_date.isoformat(),
            priority=random.randint(0, 3)
        )

        # Create 2 to 4 lineitems per order
        for l_num in range(1, random.randint(3, 5)):
            s_key = random.randint(1, 10)
            ship_date = order_date + timedelta(days=random.randint(5, 60))

            session.run(
                """
                MATCH (o:Orders {o_orderkey: $o_key})
                MATCH (s:Supplier {s_suppkey: $s_key})
                CREATE (li:Lineitem {
                    l_linenumber: $l_num,
                    l_quantity: $qty,
                    l_extendedprice: $price,
                    l_discount: $discount,
                    l_tax: $tax,
                    l_returnflag: $rflag,
                    l_linestatus: $lstatus,
                    l_shipdate: date($ship_date)
                })
                CREATE (li)-[:IN_ORDER]->(o)
                CREATE (li)-[:SUPPLIED_BY]->(s)
                """,
                o_key=o_key,
                s_key=s_key,
                l_num=l_num,
                qty=random.randint(1, 50),
                price=round(random.uniform(100.0, 5000.0), 2),
                discount=round(random.uniform(0.0, 0.10), 2),
                tax=round(random.uniform(0.0, 0.08), 2),
                rflag=random.choice(["A", "N", "R"]),
                lstatus=random.choice(["F", "O"]),
                ship_date=ship_date.isoformat()
            )

    # 7. Caso garantizado para que todos los ejemplos del menú siempre devuelvan resultados
    session.run(
        """
        MATCH (n:Nation {n_nationkey: 1}) // SPAIN (en EUROPE)
        CREATE (s:Supplier {
            s_suppkey: 999,
            s_name: 'Supplier#999',
            s_address: 'Carrer Garantia 1',
            s_phone: '+34-600-999-999',
            s_acctbal: 5000.0,
            s_comment: 'Guaranteed supplier'
        })-[:IN_NATION]->(n)
        CREATE (c:Customer {
            c_custkey: 999,
            c_name: 'Customer#999',
            c_mktsegment: 'BUILDING'
        })-[:IN_NATION]->(n)
        CREATE (p:Part {
            p_partkey: 999,
            p_mfgr: 'Manufacturer#1',
            p_type: 'STANDARD BRASS',
            p_size: 15
        })
        CREATE (s)-[:SUPPLIES {ps_supplycost: 50.0, ps_availqty: 10}]->(p)
        CREATE (o:Orders {
            o_orderkey: 999,
            o_orderdate: date('1995-05-01'),
            o_shippriority: 1
        })-[:PLACED_BY]->(c)
        CREATE (li:Lineitem {
            l_linenumber: 1,
            l_quantity: 10,
            l_extendedprice: 1000.0,
            l_discount: 0.05,
            l_tax: 0.04,
            l_returnflag: 'A',
            l_linestatus: 'F',
            l_shipdate: date('1995-05-15')
        })
        CREATE (li)-[:IN_ORDER]->(o)
        CREATE (li)-[:SUPPLIED_BY]->(s)
        """
    )

    print("Base de dades poblada amb èxit!")

def valid_date(date):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return False
    return True

def print_menu():
    print("\n Quina accio vols realitzar?\n",
          "[1] Executar query 1\n",
          "[2] Executar query 2\n",
          "[3] Executar query 3\n",
          "[4] Executar query 4\n",
          "[0] Veure el graf\n",
          "[-1] Exit")

def main():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    session = driver.session()
    populate_db(session)
    create_indexes(session)

    print_menu()
    op = int(input("Introduir el numero corresponent: "))

    while op != -1:
        if op == 0:
            for item in session.run("MATCH (n)-[r]->(m) RETURN n, r, m"):
                print(item)
        
        elif op == 1:
            date_param = input("Introdueix un shipdate de lineatems en aquest format YYYY-mm-dd (per exemple 1996-01-01): ")
            while not valid_date(date_param):
                date_param = input("Introdueix un shipdate de lineatems en aquest format YYYY-mm-dd (per exemple 1996-01-01): ")

            print("Query 1 resultats:")
            for row in query1(session, date_param):
                print(row)
        
        elif op == 2:
            size = input("Introdueix un part size (per exemple 15): ")
            while not size.isdigit():
                size = input("Introdueix un part size (per exemple 15): ")
            type_ = input("Introdueix un part type (per exemple 'BRASS'): ")
            region = input("Introdueix un nom de regio (per exemple 'EUROPE'): ")
            print("Query 2 resultats:")
            for row in query2(session, int(size), type_, region):
                print(row)
        
        elif op == 3:
            segment = input("Introdueix un mktsegment de customer (per exemple 'BUILDING'): ")
            date1 = input("Introdueix un orderdate de order en format YYYY-mm-dd (per exemple 1995-08-01): ")
            while not valid_date(date1):
                 date1 = input("Introdueix un orderdate de order en format YYYY-mm-dd (per exemple 1995-08-01): ")
            date2 = input("Introdueix un shipdate de lineitems en format YYYY-mm-dd (per exemple 1995-03-01): ")
            while not valid_date(date2):
                 date2 = input("Introdueix un shipdate de lineitems en format YYYY-mm-dd (per exemple 1995-03-01): ")

            print("Query 3 resultats:")
            for row in query3(session, segment, date1, date2):
                print(row)

        elif op == 4:
            region = input("Introdueix un nom de regio (per exemple 'EUROPE'): ")
            date_param = input("Introdueix un orderdate de order en format YYYY-mm-dd (per exemple 1995-01-01): ")
            while not valid_date(date_param):
                date_param = input("Introdueix un orderdate de order en format YYYY-mm-dd (per exemple 1995-01-01): ")
            print("Query 4 resultats:")
            for row in query4(session, region, date_param):
                print(row)

        print_menu()
        op = int(input("Introduir el numero corresponent: "))
    session.close()
    driver.close()

if __name__ == "__main__":
    main()