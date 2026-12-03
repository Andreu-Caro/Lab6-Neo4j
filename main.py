from neo4j import GraphDatabase

URI = "neo4j://127.0.0.1:7687"
AUTH = ("neo4j", "cbdelab6")

"""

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


def main():
    print("1")
    driver = GraphDatabase.driver(URI, auth=AUTH)
    cypher = """
        MATCH (n) DETACH DELETE n
        """
    driver.session().run(cypher)
    print("2")
    cypher = """
    CREATE (r1:Region {r_regionkey: 1, r_name: 'EUROPE'})
    """
    driver.session().run(cypher)
    print("3")
    cypher = """
        MATCH (r:Region)
        RETURN r
        """
    print(driver.session().run(cypher).data())
    print("4")
    
    driver.close()

if __name__ == "__main__":
    main()