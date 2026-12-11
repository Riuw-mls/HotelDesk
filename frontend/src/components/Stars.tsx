export default function Stars({ n }: { n: number }) {
  return <span className="stars" aria-label={`${n} stars`}>{"★".repeat(n)}<span className="stars-off">{"★".repeat(5 - n)}</span></span>;
}
