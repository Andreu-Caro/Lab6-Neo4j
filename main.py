import datatime as dt
from neo4j import GraphDatabase

URI = "neo4j://127.0.0.1:7687"
AUTH = ("neo4j", "cbdelab6")

"""

def create_database(session):
    session.run("MATCH (n) DETACH DELETE n")

    create_part_nodes(session)
    create_supp_nodes(session)
    create_partsupp_nodes(session)
    create_nation_nodes(session)
    create_region_nodes(session)
    create_order_nodes(session)
    create_customer_nodes(session)
    create_lineitem_nodes(session)
    create_relationships(session)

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
    return ession.run("MATCH (p: Part) "
                    "WHERE p.p_size = $size AND p.p_type ENDS WITH $type "
                    "MATCH (p)<-[:PS_PART]-(ps: PartSupp)-[:PS_SUPP]->(s: Supplier)"
                    "-[:IN_NATION]->(n: Nation)-[:IN_REGION]->(r: Region {r_name: $region}) "
                    "WITH p, min(ps.ps_supplycost) AS mincost, collect({ps: ps, s: s, n: n}) AS rows "
                    "UNWIND rows AS row "
                    "WITH p, mincost, row "
                    "WHERE row.ps.ps_supplycost = mincost "
                    "RETURN row.s.s_acctbal AS s_acctbal, row.s.s_name AS s_name, "
                    "row.n.n_name AS n_name, p.p_partkey AS p_partkey, p.p_mfgr AS p_mfgr, "
                    "row.s.s_address AS s_address, row.s.s_phone AS s_phone, "
                    "row.s.s_comment AS s_comment "
                    "ORDER BY s_acctbal DESC, n_name, s_name, p_partkey",
                    {"size": size,
                     "type": type_,
                     "region": region})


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
"""

def valid_date(date):
    try:
        dt.datetime.strptime(date, "%Y-%m-%d")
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
    #create_database(session)

    print_menu()
    op = int(input("Introduir el numero corresponent"))

    while op != -1:
        if op == 0:
            for item in session.run("MATCH (n)-[r]->(m) RETURN n, r, m"):
                print(item)
        
        elif op == 1:
            date_param = input("Introdueix un shipdate de lineatems en aquest format YYYY-mm-dd")
            while not valid_date(date_param):
                date_param = input("Introdueix un shipdate de lineatems en aquest format YYYY-mm-dd")

            print("Query 1 resultats:")
            for row in query1(session, date):
                print(row)
        
        elif op == 2:
            size = input("Introdueix un part size")
            while not size.isdigit():
                size = input("Introdueix un part size")
            type_ = input("Introdueix un part type:")
            region = input("Introdueix un nom de regio: ")
            print("Query 2 resultats:")
            for row in query2(session, int(size), type_, region):
                print(row)
        
        elif op == 3:
            segment = input("Introdueix un mktsegment de customer: ")
            date1 = valid_date("Introdueix un orderdate de order (YYYY-mm-dd): ")

            while not valid_date(date1):
                 date1 = valid_date("Introdueix un orderdate de order (YYYY-mm-dd): ")
            date2 = valid_date("Introdueix un shipdate de lineitems (YYYY-mm-dd): ")
            while not valid_date(date2):
                 date2 = valid_date("Introdueix un shipdate de lineitems (YYYY-mm-dd): ")

            print("Query 3 resultats:")
            for row in query3(session, segment, date1, date2):
                print(row)

        elif op == 4:
            region = input("Introdueix un nom de regio: ")
            date = valid_date("Introdueix un orderdate de order(YYYY-mm-dd): ")
            while not valid_date(date):
                date = valid_date("Introdueix un orderdate de order(YYYY-mm-dd): ")
            print("Query 4 resultats:")
            for row in query4(session, region, date):
                print(row)

        print_menu()
        op = int(input("Enter the corresponding number.\n"))
    session.close()
    driver.close()

if __name__ == "__main__":
    main()