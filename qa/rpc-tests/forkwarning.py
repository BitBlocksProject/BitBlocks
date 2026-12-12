#!/usr/bin/env python2
# Copyright (c) 2026 The BitBlocks developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.

# Deep-fork warning: an up-to-date peer on a chain that split beyond the reorg
# limit raises the getinfo warning; a peer stuck on an old fork doesn't.
# Regtest mining needs the temporary nMaxMoneyOut patch (see the regtest notes).
from test_framework import BitcoinTestFramework
from util import *

SPLIT = 10
BASE_ARGS = ["-whitelist=127.0.0.1", "-checkblockindex=0"]
WARNING = "split from ours more than 100 blocks ago"

def wait_until(predicate, timeout=60):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        time.sleep(0.5)
    return False

class ForkWarningTest(BitcoinTestFramework):
    def setup_chain(self):
        initialize_chain_clean(self.options.tmpdir, 3)

    def setup_network(self):
        self.nodes = start_nodes(3, self.options.tmpdir, [BASE_ARGS] * 3)
        self.is_network_split = False

    def restart(self, i):
        stop_node(self.nodes[i], i)
        self.nodes[i] = start_node(i, self.options.tmpdir, BASE_ARGS)

    def run_test(self):
        self.nodes[0].setgenerate(True, SPLIT)
        for i in (1, 2):
            connect_nodes(self.nodes[i], 0)
        assert(wait_until(lambda: all(n.getblockcount() == SPLIT for n in self.nodes)))
        for i in range(3):
            self.restart(i)

        print("Split: node0 mines 130, node1 120 (up to date), node2 15 (stuck on an old fork)")
        self.nodes[0].setgenerate(True, 130)
        self.nodes[1].setgenerate(True, 120)
        self.nodes[2].setgenerate(True, 15)
        for i in range(3):
            self.restart(i)   # so each version message announces the new height
        assert_equal(self.nodes[0].getinfo()["errors"], "")

        print("Old-fork peer: its blocks are refused, no warning")
        connect_nodes(self.nodes[2], 0)
        time.sleep(15)
        assert_equal(self.nodes[0].getblockcount(), SPLIT + 130)
        assert(WARNING not in self.nodes[0].getinfo()["errors"])

        print("Up-to-date peer on a deep fork: warning on both sides")
        connect_nodes(self.nodes[1], 0)
        assert(wait_until(lambda: WARNING in self.nodes[0].getinfo()["errors"], 60))
        assert(wait_until(lambda: WARNING in self.nodes[1].getinfo()["errors"], 60))
        assert_equal(self.nodes[0].getblockcount(), SPLIT + 130)
        assert_equal(self.nodes[1].getblockcount(), SPLIT + 120)
        with open(log_filename(self.options.tmpdir, 0, "debug.log")) as log:
            text = log.read()
        assert("is on a chain that split from ours" in text)
        print("  node0 errors: %s" % self.nodes[0].getinfo()["errors"])

if __name__ == '__main__':
    ForkWarningTest().main()
