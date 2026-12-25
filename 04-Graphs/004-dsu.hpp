#pragma once

#include "001-graph.hpp"
#include "../02-Data Structures/001-dsu.hpp"

// T: O(n + m * alpha(n)); M: O(n)
// D: alpha = the inverse Ackermann function; R: one set per component, weakly connected if g is directed
template<typename G = Graph>
DSU graphComponents(const G &g) {
    DSU res(g.n);
    for (auto e : g.edges) { res.uniteSets(e.u, e.v); }
    return res;}
