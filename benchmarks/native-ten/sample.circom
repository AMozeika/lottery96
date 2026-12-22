pragma circom 2.2.3;
include "pol_c8_lib.circom";
template Sample(){
 signal input nf_sk;
 signal input staking_sk;
 signal input nonce;
 signal input value;
 signal input epoch_nonce;
 signal input slot;
 signal output out;
 component pk=derive_public_key();
 pk.secret_key <== nf_sk;
 component sk=derive_public_key();
 sk.secret_key <== staking_sk;
 component cm=derive_note_commitment();
 cm.public_key <== pk.out;
 cm.stake_public_key <== sk.out;
 cm.nonce <== nonce;
 cm.value <== value;
 component t=ticket_calculator();
 t.note_id <== cm.out;
 t.secret_key <== staking_sk;
 t.slot <== slot;
 t.epoch_nonce <== epoch_nonce;
 out <== t.out;
}
component main=Sample();
