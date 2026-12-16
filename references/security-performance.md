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

---

## SEC-02 Endpoints declare their access (Suggest)

Each controller or action makes its access explicit: `[Authorize]` (with a policy or roles where needed), or `[AllowAnonymous]` when it really is open. Endpoints with neither are flagged as a Suggest, because the team has not historically used `[AllowAnonymous]`, and a global policy or gateway may already protect them. Ask, rather than assume they are open.

Whether a logged-in user may see a particular record is a separate, more serious check: SEC-11.

---

## SEC-03 Input is validated (Warn)

Request models and parameters are checked before use: validation attributes (`[Required]`, `[StringLength]`, `[Range]`, `[MaxLength]` on lists) in C#, schema or form validation in the frontend, explicit checks in Python. Flag unbounded strings and lists, and IDs or numbers used exactly as sent.

---

## SEC-04 No raw HTML from data (Block; Suggest for constant text)

Flag `dangerouslySetInnerHTML`, Angular `[innerHTML]`, `bypassSecurityTrustHtml` and similar, and `element.innerHTML =`. With anything that could come from a user, an API or a file, it is a cross-site scripting risk: a **Block**. With constant text only, it is safe today but fragile: a **Suggest**, with the fix being to render JSX or a template instead.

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

---

## SEC-06 No secrets in the frontend (Block)

Anything in front-end code, or in a `VITE_` / `NG_` / `REACT_APP_` environment variable, ends up in the browser and can be read by anyone. API keys with real permissions and client secrets must stay on the server; the frontend calls the API, which holds the key. Public identifiers that are designed to be visible (e.g. an Azure AD client ID) are fine.

---

## SEC-07 Secure transport and crypto (Block)

Flag:
- `http://` endpoints outside local development
- certificate checks switched off (`ServerCertificateCustomValidationCallback = (...) => true`, Python `verify=False`)
- MD5 or SHA-1 for passwords, signatures or tokens
- `Random` / `Math.random()` / Python `random` for tokens, IDs that must not be guessed, or secrets: use `RandomNumberGenerator`, `crypto.getRandomValues()` or `secrets`

---

## SEC-08 Tight CORS (Warn)

Flag `AllowAnyOrigin()` (and `*` origins in config) outside local development, and especially alongside credentials. List the front-end origins that need access.

---

## SEC-09 No path traversal (Block)

When a file path includes anything from a user or request, check the resolved path stays inside the intended folder (`Path.GetFullPath(...).StartsWith(baseFolder)`, Python `Path.resolve()` and `is_relative_to`), so `../../` cannot reach other files.

---

## SEC-10 No known-vulnerable packages (Warn)

Where the tools are available, run `npm audit --omit=dev` and `dotnet list package --vulnerable`, and report packages with known vulnerabilities and the version that fixes them. If the tools are not available, say so rather than guessing. Unlike GEN-10 (which is about age), this is about published security problems.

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

---

# Performance

## PERF-01 No queries or API calls in loops (Warn)

A database query or HTTP call inside a `foreach`, `for` or `.map()` runs once per item (the "N+1" problem). Load everything needed in one query (`Include`, a `Where(... Contains ...)`, a join) or one batched call, then loop over the results.

---

## PERF-02 Bounded queries (Warn)

List endpoints page or cap their results (`Skip` / `Take`, a maximum page size). Flag `.ToList()` / `.ToListAsync()` before `.Where()`, `.OrderBy()` or `.Count()`, which loads the whole table into memory and filters it there.

---

## PERF-03 No blocking on async (Warn)

Flag `.Result`, `.Wait()` and `.GetAwaiter().GetResult()` on tasks (use `await`), and `CancellationToken`s that a method accepts but does not pass on to the async calls it makes. CS-07 covers `ContinueWith`.

---

## PERF-04 Reuse HttpClient (Warn)

`new HttpClient()` per call can run the machine out of sockets under load. Use `IHttpClientFactory` (or a typed client registered in `Program.cs`).

---

## PERF-05 Read-only queries don't track (Suggest)

EF queries that only read use `AsNoTracking()`. Where only some fields are needed, project to a DTO with `Select` rather than loading whole entities or deep `Include` chains.

---

## PERF-06 Efficient lookups (Suggest)

Flag nested loops over the same data, and `.find()` / `.filter()` / `.Where()` / `.FirstOrDefault()` inside a loop, where building a `Map`, `Dictionary` or `HashSet` once would turn O(n²) work into O(n).

---

## PERF-07 No string building in loops (Suggest)

Building a string with `+=` inside a loop copies it every time. Use `StringBuilder` in C#, and collect parts then `join` in JavaScript and Python.

---

## PERF-08 No wasted React renders (Suggest)

Flag expensive calculations in a component's body that run on every render (wrap in `useMemo`), new objects or functions passed as props to memoised children (`useCallback` / `useMemo`), and array indexes used as `key` on lists that can be reordered, filtered or edited.

---

## PERF-09 Small bundles (Suggest)

Flag imports that pull in a whole library for one function (`import _ from 'lodash'`, `import * as d3`), and heavy libraries with lighter alternatives (`moment`: use `date-fns` or the built-in `Intl`). Import only what is used.

---

## PERF-10 Don't do the same work twice (Suggest)

Flag the same expensive call, query, calculation or file read repeated where the first result could be kept and reused, e.g. reading a whole file once to count its rows and again to process them.
