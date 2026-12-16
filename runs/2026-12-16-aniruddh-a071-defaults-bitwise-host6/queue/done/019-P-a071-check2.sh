#!/usr/bin/env bash
#QUEUE after=018-P-a071-check
# A-071: the check (bit-identity + ctest) again on the final commit (tests pinned to FP64 tendencies); package 0
TAG=a071b BR=aniruddh/A-071-v9-levers-default C=4deea94aff MAIN=f2e2835a95 bash results/a071/check.sh
