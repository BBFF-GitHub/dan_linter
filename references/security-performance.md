# Security and performance rules

Applies to code in every stack: C#, the frontend (Angular, TypeScript, React) and Python. Read it alongside the stack's own rule file. Some security rules already live elsewhere and stay there: GEN-01 (secrets), PY-06 (dangerous Python calls), DOC-05 (credentials in docs), CS-06 / CS-08 (exceptions) and GEN-10 (outdated dependencies).

If AI can review code for performance and security, the Dan Linter should. They make the linter a reviewer with a security and performance eye, not a penetration test or a full security scanner, and they complement SonarCloud by catching problems before code is committed.

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

## Contents

- SEC-01 No injection (Block)
- SEC-02 Endpoints declare their access (Suggest)
- SEC-03 Input is validated (Warn)
- SEC-04 No raw HTML from data (Block; Suggest for constant text)
- SEC-05 No sensitive data in logs or errors (Warn)
- SEC-06 No secrets in the frontend (Block)
- SEC-07 Secure transport and crypto (Block)
- SEC-08 Tight CORS (Warn)
- SEC-09 No path traversal (Block)
- SEC-10 No known-vulnerable packages (Warn)
- SEC-11 Records are checked against the user (Block)
- PERF-01 No queries or API calls in loops (Warn)
- PERF-02 Bounded queries (Warn)
- PERF-03 No blocking on async (Warn)
- PERF-04 Reuse HttpClient (Warn)
- PERF-05 Read-only queries don't track (Suggest)
- PERF-06 Efficient lookups (Suggest)
- PERF-07 No string building in loops (Suggest)
- PERF-08 No wasted React renders (Suggest)
- PERF-09 Small bundles (Suggest)
- PERF-10 Don't do the same work twice (Suggest)

`scripts/check_lines.py` marks lines worth checking against several of these rules (e.g. `dangerouslySetInnerHTML`, `.Result`, `new HttpClient(`, `FromSqlRaw`). Treat its marks as leads: read the code before reporting.

---

# Security

## SEC-01 No injection (Block)

Never build a database query or shell command by joining strings with values in them. Use parameters.

Bad:
```csharp
db.Risks.FromSqlRaw($"SELECT * FROM Risks WHERE ProjectId = {projectId}");
```

Good:
```csharp
db.Risks.FromSqlInterpolated($"SELECT * FROM Risks WHERE ProjectId = {projectId}");
db.Risks.Where(r => r.ProjectId == projectId);
```

**Why it matters:** A query or command built from strings lets an attacker change what it does, from reading every record to deleting tables or running commands on the server.

**Industry standard:** OWASP Top 10:2025 A05 Injection; CWE-89 (SQL injection) and CWE-78 (OS command injection); OWASP SQL Injection Prevention Cheat Sheet.

---

## SEC-02 Endpoints declare their access (Suggest)

Each controller or action makes its access explicit: `[Authorize]` (with a policy or roles where needed), or `[AllowAnonymous]` when it really is open. Endpoints with neither are flagged as a Suggest, because the team has not historically used `[AllowAnonymous]`, and a global policy or gateway may already protect them. Ask, rather than assume they are open.

Whether a logged-in user may see a particular record is a separate, more serious check: SEC-11.

**Why it matters:** Explicit access rules mean a new endpoint cannot go live open by accident, and reviewers can see who is allowed to call it.

**Industry standard:** OWASP Top 10:2025 A01 Broken Access Control (deny by default); ASP.NET Core authorisation guidance on fallback policies.

---

## SEC-03 Input is validated (Warn)

Request models and parameters are checked before use: validation attributes (`[Required]`, `[StringLength]`, `[Range]`, `[MaxLength]` on lists) in C#, schema or form validation in the frontend, explicit checks in Python. Flag unbounded strings and lists, and IDs or numbers used exactly as sent.

**Why it matters:** Unchecked input is the starting point for most attacks and many crashes: huge strings, negative quantities, or IDs the user should never be sending.

**Industry standard:** OWASP Input Validation Cheat Sheet; OWASP Top 10:2025 A05 Injection.

---

## SEC-04 No raw HTML from data (Block; Suggest for constant text)

Flag `dangerouslySetInnerHTML`, Angular `[innerHTML]`, `bypassSecurityTrustHtml` and similar, and `element.innerHTML =`. With anything that could come from a user, an API or a file, it is a cross-site scripting risk: a **Block**. With constant text only, it is safe today but fragile: a **Suggest**, with the fix being to render JSX or a template instead.

**Why it matters:** HTML built from data lets an attacker run script in another user's browser (cross-site scripting), stealing their session or acting as them.

**Industry standard:** CWE-79 (cross-site scripting); OWASP Cross Site Scripting Prevention Cheat Sheet; OWASP Top 10:2025 A05 Injection.

---

## SEC-05 No sensitive data in logs or errors (Warn)

Do not log tokens, passwords, connection strings or personal data, and do not return exception messages or stack traces to the client. Log the detail on the server; send the client a general message.

Bad:
```csharp
return StatusCode(500, ex.ToString());
```

Good:
```csharp
logger.LogError(ex, "Failed to save meal plan {Id}", id);
return Problem("The meal plan could not be saved.");
```

**Why it matters:** Logs are kept for a long time and read by many people, and error details sent to the browser show an attacker how the system works.

**Industry standard:** CWE-532 (sensitive information in log files) and CWE-209 (error messages containing sensitive information); OWASP Logging Cheat Sheet.

---

## SEC-06 No secrets in the frontend (Block)

Anything in front-end code, or in a `VITE_` / `NG_` / `REACT_APP_` environment variable, ends up in the browser and can be read by anyone. API keys with real permissions and client secrets must stay on the server; the frontend calls the API, which holds the key. Public identifiers that are designed to be visible (e.g. an Azure AD client ID) are fine.

**Why it matters:** Everything in frontend code is downloaded to the browser, where anyone can read it with the developer tools, so a secret there is public.

**Industry standard:** CWE-798 (hard-coded credentials); the Vite documentation warns that `VITE_` variables are exposed to the client.

---

## SEC-07 Secure transport and crypto (Block)

Flag:
- `http://` endpoints outside local development
- certificate checks switched off (`ServerCertificateCustomValidationCallback = (...) => true`, Python `verify=False`)
- MD5 or SHA-1 for passwords, signatures or tokens
- `Random` / `Math.random()` / Python `random` for tokens, IDs that must not be guessed, or secrets: use `RandomNumberGenerator`, `crypto.getRandomValues()` or `secrets`

**Why it matters:** Unencrypted connections and switched-off certificate checks let anyone on the network read or change the traffic, including tokens and passwords.

**Industry standard:** OWASP Top 10:2025 A04 Cryptographic Failures; CWE-319 (cleartext transmission) and CWE-295 (improper certificate validation).

---

## SEC-08 Tight CORS (Warn)

Flag `AllowAnyOrigin()` (and `*` origins in config) outside local development, and especially alongside credentials. List the front-end origins that need access.

**Why it matters:** An open CORS policy lets any website call the API from a user's browser, and with credentials allowed, that site can act as the user.

**Industry standard:** OWASP Top 10:2025 A02 Security Misconfiguration; CWE-942 (permissive cross-domain policy); Microsoft's ASP.NET Core CORS guidance.

---

## SEC-09 No path traversal (Block)

When a file path includes anything from a user or request, check the resolved path stays inside the intended folder (`Path.GetFullPath(...).StartsWith(baseFolder)`, Python `Path.resolve()` and `is_relative_to`), so `../../` cannot reach other files.

**Why it matters:** A file name containing `../` can walk out of the intended folder and read or overwrite any file the app can reach, such as config files holding secrets.

**Industry standard:** CWE-22 (path traversal); OWASP Top 10:2025 A01 Broken Access Control.

---

## SEC-10 No known-vulnerable packages (Warn)

Where the tools are available, run `npm audit --omit=dev` and `dotnet list package --vulnerable`, and report packages with known vulnerabilities and the version that fixes them. If the tools are not available, say so rather than guessing. Unlike GEN-10 (which is about age), this is about published security problems.

**Why it matters:** Known vulnerabilities are published, so attackers scan for them; an unpatched package is one of the easiest ways in.

**Industry standard:** OWASP Top 10:2025 A03 Software Supply Chain Failures.

---

## SEC-11 Records are checked against the user (Block)

When an endpoint loads, changes or deletes a record by ID, it checks that the current user is allowed to: that the record belongs to their client, project or account, or that their role allows it. Otherwise any logged-in user can reach anyone's data by changing the ID in the URL.

Bad:
```csharp
MealPlan? plan = await db.MealPlans.FirstOrDefaultAsync(m => m.Id == id, ct);
```

Good:
```csharp
MealPlan? plan = await db.MealPlans.FirstOrDefaultAsync(m => m.Id == id && m.HouseholdId == CurrentHouseholdId, ct);
```

**Why it matters:** Without this check, any signed-in user can read or change anyone's data just by changing the ID in the URL, one of the most common real-world breaches.

**Industry standard:** OWASP Top 10:2025 A01 Broken Access Control; CWE-639 (authorisation bypass through a user-controlled key, often called IDOR).

---

# Performance

## PERF-01 No queries or API calls in loops (Warn)

A database query or HTTP call inside a `foreach`, `for` or `.map()` runs once per item (the "N+1" problem). Load everything needed in one query (`Include`, a `Where(... Contains ...)`, a join) or one batched call, then loop over the results.

**Why it matters:** A query inside a loop runs once per item, so a page that is quick with ten records grinds to a halt with a thousand (the "N+1" problem).

**Industry standard:** Microsoft's EF Core "Efficient Querying" guidance.

---

## PERF-02 Bounded queries (Warn)

List endpoints page or cap their results (`Skip` / `Take`, a maximum page size). Flag `.ToList()` / `.ToListAsync()` before `.Where()`, `.OrderBy()` or `.Count()`, which loads the whole table into memory and filters it there.

**Why it matters:** Unbounded queries get slower and use more memory as the data grows, until one request can take the server down. Filtering in memory loads the whole table first.

**Industry standard:** Microsoft's EF Core "Efficient Querying" and "Pagination" guidance.

---

## PERF-03 No blocking on async (Warn)

Flag `.Result`, `.Wait()` and `.GetAwaiter().GetResult()` on tasks (use `await`), and `CancellationToken`s that a method accepts but does not pass on to the async calls it makes. CS-07 covers `ContinueWith`.

**Why it matters:** Blocking on async code ties up a thread while it waits, which under load starves the server of threads and can deadlock. Passing on cancellation tokens lets abandoned requests stop working.

**Industry standard:** Microsoft's ASP.NET Core performance best practices ("avoid blocking calls").

---

## PERF-04 Reuse HttpClient (Warn)

`new HttpClient()` per call can run the machine out of sockets under load. Use `IHttpClientFactory` (or a typed client registered in `Program.cs`).

**Why it matters:** Each `new HttpClient()` opens connections that linger after it is disposed, so under load the server runs out of sockets.

**Industry standard:** Microsoft's "Guidelines for using HttpClient" (`IHttpClientFactory`).

---

## PERF-05 Read-only queries don't track (Suggest)

EF queries that only read use `AsNoTracking()`. Where only some fields are needed, project to a DTO with `Select` rather than loading whole entities or deep `Include` chains.

**Why it matters:** Tracking costs memory and time for every entity loaded, which is wasted when nothing is saved. Projecting to a DTO loads only the columns needed.

**Industry standard:** Microsoft's EF Core "Tracking vs. No-Tracking Queries" guidance.

---

## PERF-06 Efficient lookups (Suggest)

Flag nested loops over the same data, and `.find()` / `.filter()` / `.Where()` / `.FirstOrDefault()` inside a loop, where building a `Map`, `Dictionary` or `HashSet` once would turn O(n²) work into O(n).

**Why it matters:** Searching a list inside a loop multiplies the work, so it grows with the square of the data. A dictionary or set lookup keeps it in step with the data.

**Industry standard:** General algorithmic complexity practice (O(n²) to O(n)).

---

## PERF-07 No string building in loops (Suggest)

Building a string with `+=` inside a loop copies it every time. Use `StringBuilder` in C#, and collect parts then `join` in JavaScript and Python.

**Why it matters:** Strings cannot be changed in place, so `+=` in a loop copies the whole string every time, which gets slow quickly as it grows.

**Industry standard:** Microsoft's `StringBuilder` guidance; the Python documentation recommends `str.join` for the same reason.

---

## PERF-08 No wasted React renders (Suggest)

Flag expensive calculations in a component's body that run on every render (wrap in `useMemo`), new objects or functions passed as props to memoised children (`useCallback` / `useMemo`), and array indexes used as `key` on lists that can be reordered, filtered or edited.

**Why it matters:** Wasted renders make the interface feel sluggish, and index keys can mix up list items, and their input state, when the list changes.

**Industry standard:** React documentation on `useMemo`, `useCallback`, `memo` and keys ("Rendering Lists").

---

## PERF-09 Small bundles (Suggest)

Flag imports that pull in a whole library for one function (`import _ from 'lodash'`, `import * as d3`), and heavy libraries with lighter alternatives (`moment`: use `date-fns` or the built-in `Intl`). Import only what is used.

**Why it matters:** Every kilobyte of JavaScript has to be downloaded and parsed before the page works, which hits users on slow connections and phones hardest.

**Industry standard:** web.dev guidance on reducing JavaScript payloads (tree shaking); Moment.js's own project status page recommends lighter alternatives.

---

## PERF-10 Don't do the same work twice (Suggest)

Flag the same expensive call, query, calculation or file read repeated where the first result could be kept and reused, e.g. reading a whole file once to count its rows and again to process them.

**Why it matters:** Repeating the same expensive work costs time, and server money, for no gain.

**Industry standard:** General practice (caching and memoisation).
