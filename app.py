"""Second Look | one local pair per run, no third-party services."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import token_urlsafe
from urllib.parse import parse_qs
from pathlib import Path

# Observation, actions, correct index, feedback. No user-supplied prose.
TRACKS = {
    "rates": ("Check the denominator", "Is the count rising, or is the group getting bigger?",
        ("Complaints doubled from 8 to 16 after a release. Orders rose from 100 to 400. What would you report?",
         ["Quality got worse.", "Complaints per order fell from 8% to 4%.", "The release fixed half the bugs."], 1,
         "Divide complaints by orders in each period. The rate halved, but we cannot credit the release without more evidence."),
        ("Last month 18 of 60 members finished a book. This month 24 of 120 did. What belongs in the monthly review?",
         ["Completion fell by 10 percentage points.", "Reading improved because six more people finished.", "The new books discouraged readers."], 0,
         "18/60 is 30% and 24/120 is 20%. The difference is ten percentage points. We do not know why.")),
    "cause": ("Question a cause", "What else changed at the same time, and how could you separate its effect?",
        ("Support requests fell after a help page went live. A sale also ended that day. How would you test whether the page helped?",
         ["Ask the writer whether the page is clearer.", "Credit the page and roll it out everywhere.", "Compare randomly assigned versions over the same dates and track requests per visitor."], 2,
         "The end of the sale could explain the drop. A concurrent comparison keeps both groups exposed to the same calendar events."),
        ("A bus company launched an app during school holidays. Trips became faster. What would make the app explanation more convincing?",
         ["Count app downloads.", "Randomly enable the app on comparable routes and compare times over the same weeks.", "Compare all holiday trips with term-time trips."], 1,
         "School traffic is an alternative explanation. Concurrent comparable routes help separate the app effect from the holiday.")),
}
CSS = Path(__file__).with_name('style.css').read_text(encoding='utf-8-sig')
def card(role, title, content):
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Second Look</title><style>{CSS}</style>
<main><header><b>◐ &nbsp;Second Look</b><small>Reasoning practice</small></header>
<article><em>{role}</em><h1>{title}</h1>{content}</article>
<footer>Local prototype · One pair per session · No chat · Restarting clears progress.</footer></main></html>"""

def choices(labels, values, step, button):
    rows = ''.join(f'<label><input required type="radio" name="choice" value="{v}">{label}</label>'
                   for label, v in zip(labels, values))
    return f'<form method="post"><input type="hidden" name="step" value="{step}">{rows}<button>{button} →</button></form>'

class Pair:
    def __init__(self):
        self.coach = '/coach/' + token_urlsafe(15)
        self.learner = '/learner/' + token_urlsafe(15)
        self.track = None
        self.answers = []

    def update(self, path, step, choice):
        if path == self.coach and self.track is None and step == 'assign' and choice in TRACKS:
            self.track = choice
            return True
        if (path == self.learner and self.track and len(self.answers) < 2
                and step == str(len(self.answers)) and choice in ('0','1','2')):
            self.answers.append(int(choice))
            return True
        return False

    def render(self, path):
        if path not in (self.coach, self.learner):
            return None
        coach = path == self.coach
        if not self.track:
            if coach:
                return card('Coach', 'Which habit needs practice?',
                    '<p>Pick one habit. The learner gets a challenge, then a hint and a different case. You see only the results.</p>' +
                    choices([v[0] for v in TRACKS.values()], TRACKS, 'assign', 'Assign practice'))
            return card('Learner','Waiting for a challenge',f'<a href="{path}">Check again</a>')
        name, hint, first, second = TRACKS[self.track]
        n = len(self.answers)
        outcomes = [answer == case[2] for answer, case in zip(self.answers, (first,second))]
        if coach:
            statuses = [('Correct' if yes else 'Try again') for yes in outcomes]+['Waiting']*(2-n)
            result = ''.join(f'<p>{label} &nbsp; <strong>{status}</strong></p>' for label,status in
                zip(('First case','New case'), statuses))
            if n < 2:
                result += f'<a href="{path}">Refresh progress</a>'
            else:
                result += '<aside>'+{(False,True):'A promising change. Check again tomorrow with a fresh case.',
                   (True,True):'Both answers were correct. Try a harder case without hints.',
                   (True,False):'The second context was harder. Practice the same habit in another setting.',
                   (False,False):'Try a worked example before another independent attempt.'}[tuple(outcomes)]+'</aside>'
                result += '<p>Two answers cannot establish mastery. No learner text or individual choices are shared.</p>'
            return card('Coach',name,f'<progress max="2" value="{n}"></progress><p>{n} of 2 cases complete</p>'+result)
        if n == 2:
            return card('Learner','What changed?',f'<aside>{"Correct" if outcomes[1] else "Worth revisiting"} · {second[3]}</aside>'
                f'<h2>{name}</h2><p>{hint}</p><p>Try explaining the rule aloud without the examples. Tomorrow, find it in a new situation.</p>')
        prompt, options, _, _ = (first, second)[n]
        guidance = ''
        if n:
            guidance = f'<aside><strong>{"Correct" if outcomes[0] else "Take a second look"}</strong><p>{first[3]}</p>{hint}</aside>'
        return card(f'Learner · {n+1} of 2','A new setting' if n else 'Your first call',guidance+f'<p>{prompt}</p>'+
                    choices(options,range(3),n,'Check answer' if not n else 'Finish practice'))

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_GET(self):
        page = self.server.pair.render(self.path)
        if not page:
            return self.send_error(404)
        data = page.encode()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        length = self.headers.get('Content-Length','')
        if not length.isdigit() or len(length)>4 or not 0<int(length)<=256:
            return self.send_error(400)
        data = parse_qs(self.rfile.read(int(length)).decode('utf8','replace'))
        if (set(data) != {'choice','step'} or any(len(v)!=1 for v in data.values()) or
                not self.server.pair.update(self.path,data['step'][0],data['choice'][0])):
            return self.send_error(409,'Invalid or stale action. Reload your original link.')
        self.send_response(303)
        self.send_header('Location',self.path)
        self.end_headers()

if __name__ == '__main__':
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        server.pair=Pair()
        print('Open both links in separate tabs on this computer.')
        for url in (server.pair.coach, server.pair.learner):
            print(f'http://127.0.0.1:{server.server_port}{url}',flush=True)
        server.serve_forever()
