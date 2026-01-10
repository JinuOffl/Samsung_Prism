export async function getTwinData(companies) {
  const res = await fetch("http://127.0.0.1:8001/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ companies })
  })
  return res.json()
}
