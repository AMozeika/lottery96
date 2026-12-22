use lottery96::{Lottery,modulus};
use std::{io::{self,BufRead}, num::NonZeroU64};
fn main(){
 let p=modulus();
 for line in io::stdin().lock().lines(){
  let l=line.unwrap();
  let mut fields=l.split_whitespace();
  let a=fields.next().unwrap().parse().unwrap();
  let b=fields.next().unwrap().parse().unwrap();
  let cfg=Lottery::new(a,b).unwrap();
  let d=NonZeroU64::new(fields.next().unwrap().parse().unwrap()).unwrap();
  let rate=cfg.rate(d);
  for x in fields {
   let v=x.parse().unwrap();
   let t=cfg.threshold(d,v);
   assert!(t<p);
   assert_eq!(cfg.wins(d,v,&t),Some(false));
   if t.bits()>0 {assert_eq!(cfg.wins(d,v,&(&t-1u8)),Some(true));}
   println!("{a} {b} {d} {v} {rate} {t}");
  }
 }
}
