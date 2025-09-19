import React, {useEffect, useState} from 'react';
import axios from 'axios';
export default function Dashboard(){
  const [transactions,setTransactions]=useState([]);
  useEffect(()=>{ fetch(); },[]);
  async function fetch(){ const res = await axios.get('/api/transactions/').catch(()=>({data:[]})); setTransactions(res.data || []); }
  async function addManual(){
    const amt = prompt('Amount (e.g. -12.50 for expense, 100.00 for income):');
    const cat = prompt('Category (groceries, coffee, salary):');
    const acctRes = await axios.get('/api/accounts/').catch(()=>({data:[]}));
    const acct = (acctRes.data || [])[0];
    if(!acct){ alert('No account'); return; }
    await axios.post('/api/add/', {account_id: acct.id, amount: amt, category: cat}).catch(()=>alert('failed'));
    fetch();
  }
  return (<div>
    <button onClick={addManual}>Add Manual Transaction</button>
    <h2>Recent Transactions</h2>
    <table border='1' cellPadding='8'><thead><tr><th>Date</th><th>Amount</th><th>Category</th><th>Memo</th></tr></thead><tbody>{transactions.map(t=>(<tr key={t.id}><td>{new Date(t.created_at).toLocaleString()}</td><td>{(t.amount_cents/100).toFixed(2)}</td><td>{t.category}</td><td>{t.memo}</td></tr>))}</tbody></table>
    <p>Tip: You can call your Twilio number and say "I spent 20 dollars on groceries" or SMS "spent 12.50 coffee".</p>
  </div>);
}
