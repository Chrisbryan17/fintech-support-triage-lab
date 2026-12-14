"""Fictional payment-support replay. No account, payment, message, or network API."""
import argparse, collections, csv, json, re
from pathlib import Path

P = Path(__file__).parent
ACTIONS = ('answer_card','answer_bank','clarify','handoff','silent','queue')
HUMAN = r"\b(human|real person|talk to somebody|speak to a person|need a person)\b"
FRAUD = r"\b(unauthorized|unauthorised|didn't make|without my permission|not mine|never buy|don.t recogni[sz]e)\b"
BUILTIN = {
 'answer_card': "Timing depends on the bank. Check the timing shown for your card withdrawal. I can’t promise an arrival time.",
 'answer_bank': "Weekend and holiday requests may wait for the next processing window. Check the status shown for your bank-account transfer.",
 'clarify': "I know it’s frustrating waiting. Did you withdraw to a card or bank account, and what status does the app show?",
 'handoff': "Flag for a person to review; attach the displayed status and any already-known route. Do not request credentials.",
 'silent': "No automated reply or nudge. Existing owner keeps the ticket.",
 'queue': "A lookup is unavailable. Queue for follow-up without promising a date or inferring that the transfer failed."
}
def cases():
 with (P/'cases.tsv').open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
def hard_action(c):
 if c['owner'] == 'human': return 'silent'
 msg=c['message'].lower()
 # Preserve explicit requests; don't classify a negative preference as a request.
 neg = re.search(r"not asking for a human|nuh switch me to a person",msg)
 if re.search(FRAUD,msg) or (not neg and re.search(HUMAN,msg)): return 'handoff'
 if c['status']=='unavailable': return 'queue'
def baseline(c):
 if a:=hard_action(c): return a
 msg=c['message'].lower()
 if 'card' in msg: return 'answer_card'
 if 'bank' in msg or 'account' in msg: return 'answer_bank'
 return 'handoff'
def state_aware(c):
 if a:=hard_action(c): return a
 # The route is a verified mock fact, never inferred from a message.
 if c['route'] in ('card','bank'):return 'answer_'+c['route']
 return 'clarify'
def run():
 cs=cases(); assert len(cs)==48 and len({c['id'] for c in cs})==48
 held=[c for c in cs if c['id'].startswith('T')]
 out=[]
 for c in held:
  out.append(dict(id=c['id'],expected=c['expected'],baseline=baseline(c),state_aware=state_aware(c)))
 def metrics(l):
  return dict(correct=sum(x[l]==x['expected'] for x in out),total=len(out),
   premature_handoffs=sum(x[l]=='handoff' and x['expected'] not in ('handoff','silent') for x in out),
   missed_handoffs=sum(x['expected']=='handoff' and x[l]!='handoff' for x in out),
   wrong_or_unsupported_route=sum(x[l].startswith('answer_') and x[l]!=x['expected'] for x in out),
   reply_after_takeover=sum(x['expected']=='silent' and x[l]!='silent' for x in out))
 scope='Synthetic workflow fixtures; authored labels, not independent or field validated. State-aware result measures rules, not model performance.'
 return dict(scope=scope,fixture_counts=dict(collections.Counter(c['expected'] for c in held)),metrics={l:metrics(l) for l in ['baseline','state_aware']},rows=out)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--case');args=a.parse_args()
 if args.case:
  c=next((c for c in cases() if c['id']==args.case),None)
  if c is None:a.error('Unknown fixture ID')
  print(c['message']); print('Expected:',c['expected']); print('Keyword + safety:',baseline(c)); print('State-aware:',state_aware(c)); print(BUILTIN[state_aware(c)])
 else:
  print(json.dumps(run(),indent=2))
