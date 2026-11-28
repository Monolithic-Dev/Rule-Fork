import Image from "next/image";
import Link from "next/link";

export function Brand() {
  return <Link href="/" className="rf-brand"><Image src="/icon.svg" width={36} height={36} alt="" />RuleFork</Link>;
}
