#!/bin/sh
set -ex

ipfs bootstrap rm all
#ipfs bootstrap add /ip4/172.16.239.11/tcp/4001/p2p/12D3KooWLDTzM1w1b33hGukQTLjZ8PfRHkQaTuxUm29m1Ht91emg
#ipfs bootstrap add /ip4/172.16.239.12/tcp/4001/p2p/12D3KooWJK5ex3kHibTBSLKAKR61bnF7MxzGtMumFyyV7YddJqUQ

cp swarm.key /data/ipfs/

ipfs config --json AutoConf.Enabled false