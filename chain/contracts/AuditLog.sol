// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract AuditLog {
    mapping(uint256 => bytes32) public globalModel;
    mapping(uint256 => mapping(uint256 => bytes32)) public clientUpdate;
    mapping(uint256 => uint256) public clientCount;

    event RoundLogged(uint256 indexed round, bytes32 globalHash, uint256 clients);

    function logRound(
        uint256 round,
        bytes32[] calldata clientHashes,
        bytes32 globalHash
    ) external {
        require(globalModel[round] == bytes32(0), "round already logged");
        for (uint256 i = 0; i < clientHashes.length; i++) {
            clientUpdate[round][i] = clientHashes[i];
        }
        clientCount[round] = clientHashes.length;
        globalModel[round] = globalHash;
        emit RoundLogged(round, globalHash, clientHashes.length);
    }
}
