BitBlocks Core version 1.3.1 is now available from:

  <https://github.com/BitBlocksProject/BitBlocks/releases>

This is a new patch version release. It brings back nodes that were left on
the forks of December 2026 and removes the causes of those forks. Upgrading
is strongly recommended for everyone, and urgently for stakers and for
operators of nodes that other nodes connect to (seeds, masternodes,
explorers, exchanges).

Please report bugs using the issue tracker at github:

  <https://github.com/BitBlocksProject/BitBlocks/issues>

How to Upgrade
==============

Shut down the old wallet completely, then install the new version over it
(Windows) or replace the binaries (Linux). Your wallet and block data are kept.
Always keep a backup of `wallet.dat` before upgrading.

No reindex is required. A node that is on one of the forks listed below undoes
the forked blocks automatically on the first start; this can take a few
minutes and shows "Returning to the correct block chain..." while it runs.

Compatibility
==============

Release binaries are provided for 64-bit Linux (x86_64) and 64-bit Windows.

This release does not change the protocol version (71001) and has no hard
fork or activation height. All changes are local policy: blocks are judged
exactly as by 1.3.0, apart from the new checkpoints.

Notable Changes
===============

### New checkpoints

The main chain is the one that continues through these blocks:

| Height | Block | First block after the fork at |
|---|---|---|
| 4199897 | `e35e2ebb4ea50b37667de368e46ba0d065099b692ab2b67ee28f105b53e81986` | 4199896 (1 December) |
| 4214440 | `f4669a0fb85fef97af38169ee04b9d4759c59be8bbef90abb2a8b8379090dad1` | 4214439 (11 December) |
| 4215805 | `e0bf4c09fce7412ce18bb55b0a4826d05fa7a39eda24c5ffac071d61ac27d085` | 4215804 (12 December) |

A node on any of those forks returns to the main chain on the first start.
To check a node, compare `bitblocks-cli getblockhash <height>` with the table.

### Duplicate-stake check no longer splits the network

A staker that loses a race for a block keeps the same stake kernel (it depends
on the coin and the time, not on the previous block) and uses it again on the
next block. Nodes that had seen the losing block threw the winning one away
as a "duplicate proof-of-stake", for good: on 12 December that split the
network at block 4215804. The check now only drops a second block that uses
the same stake on the same previous block, which is what it exists to stop.
The stake of any other block is still checked against its own branch.

### Staking pauses when the node looks cut off

Every December fork started with a group of nodes that stopped receiving
blocks for a few minutes and went on staking a branch of their own; after 100
blocks such a branch can no longer be undone. A staking node now pauses after
it has staked 18 blocks in a row with none coming from a peer, until a peer's
block arrives or 30 minutes pass without a new block. An isolated node then
adds one block every 30 minutes, so its branch needs about 40 hours, instead
of about 100 minutes, to grow past the 100-block limit, which leaves time to
reconnect. The pause is reported by `getstakingstatus`
(`stakingpaused`) and in the log.

### Warning when a peer is on another chain

When a peer whose chain is up to date sends blocks from a chain that split from
ours more than 100 blocks ago, `getinfo` ("errors") and the GUI now show a
warning for 30 minutes: either that peer or this node is on a fork. Compare
your best block with other nodes or the block explorer. Nodes stuck on old
forks for a long time don't trigger it.

### Faster recovery from dead connections

A peer that doesn't answer a ping within 5 minutes is now disconnected
(it was 20 minutes), so a connection that died silently is replaced quickly
instead of leaving the node without blocks.

### Staker fixes

- A block arriving while the staker built its own made it rewrite the
  coinbase with a stale height, and the staked block was rejected ("block
  height mismatch in coinbase"). Blocks are now built against a single tip.
- Coinstakes no longer pay a fee, which PoS destroys.
- Auto-combine of dust caps its inputs to a standard transaction size.

New and changed options
=======================

- `-stakeisolationblocks=<n>`: pause staking after `<n>` blocks in a row
  staked by this node with none from a peer; 0 disables (default: 18).
- `-stakeisolationwait=<n>`: resume staking paused by
  `-stakeisolationblocks` after `<n>` minutes without a new block
  (default: 30).
- `getstakingstatus` has a new field, `stakingpaused`, with the reason staking
  is paused, or an empty string.

1.3.1 Change log
=================

### Consensus and block validation
- `3dc6415` chainparams: fix the 4199896 checkpoint height and add two more
- `57b2c99` chainparams: add a checkpoint after the fork at 4199902
- `895db5e` main: key the duplicate-stake guard by parent block

### Mempool and relay policy
- `52ebc79` obfuscation: limit masternodes to one free dstx per dsq

### Wallet and staking
- `b0e27b7` miner: build PoS blocks against a single chain tip
- `037d86b` miner: rebuild the PoS coinbase instead of editing it in place
- `e6a68b8` miner: pause staking when the node looks cut off from the network
- `e071929` wallet: do not charge a fee on coinstake transactions
- `f7a4fc3` wallet: cap AutoCombineDust inputs to a standard transaction size

### Network
- `3451e23` net: drop peers that don't answer a ping within 5 minutes

### Build System
- `f952012` build: bump version to 1.3.1

### Tests
- `ffd5708` test: cover the deep-fork peer warning

## Credits

Thanks to everyone who directly contributed to this release:
- Healseyn (Edson Guimarães)
