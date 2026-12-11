# Held-out evidence review

Thirty questions, six per task, chosen with seed 20261211. Within each task, selection favors underrepresented repositories. Comparisons count for both sides.

Judge whether the gold spans support the question and flag missing evidence. Record potentially missing paths or lines in the notes. Leave uncertain judgments blank. Use the CSV for machine-readable annotations.

## hooks+color-01 · compare_projects

Compare how pyproject-hooks and fatih/color handle absent or unsuitable execution environments for backend import and terminal output.

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:76–76`

```text
76      except ImportError:
```

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:78–78`

```text
78          raise BackendUnavailable(msg, traceback.format_exc())
```

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:22–22`

```text
22  	NoColor = noColorIsSet() || os.Getenv("TERM") == "dumb" || !stdoutIsTerminal()
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-x-19 · compare_projects

Compare where the two Python libraries turn file contents into structured objects.

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:36–36`

```text
36          return json.load(f)
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/serializer.py:347–347`

```text
347          return self.loads(f.read(), salt)
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-x-08 · compare_projects

Compare where fatih/color composes text with the escape prefix and where go-colorable converts the title payload.

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:476–476`

```text
476  	return c.format() + s + c.unformat()
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:421–421`

```text
421  		title8, err := syscall.UTF16PtrFromString(string(title))
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-x-05 · compare_projects

Which Go library owns the package color option, and which one supplies a platform-dependent output adapter?

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:22–22`

```text
22  	NoColor = noColorIsSet() || os.Getenv("TERM") == "dumb" || !stdoutIsTerminal()
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:110–110`

```text
110  		if r, _, _ := procGetConsoleMode.Call(file.Fd(), uintptr(unsafe.Pointer(&mode))); r != 0 && mode&cENABLE_VIRTUAL_TERMINAL_PROCESSING != 0 {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-x-14 · compare_projects

Compare how a pyproject-hooks exception keeps backend traceback information and how an ItsDangerous payload error keeps the underlying exception.

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:56–56`

```text
56          self.traceback = traceback or ""
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/exc.py:106–106`

```text
106          self.original_error: Exception | None = original_error
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-x-12 · compare_projects

How do fatih/color and go-colorable handle unsupported ANSI attributes at the generation and text-filtering levels?

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:489–489`

```text
489  		ra, ok := mapResetAttributes[v]
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `noncolorable.go:41–41`

```text
41  		if c2 != 0x5b {
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `noncolorable.go:50–50`

```text
50  			if ('a' <= c && c <= 'z') || ('A' <= c && c <= 'Z') || c == '@' {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## its-17 · explain_implementation

Where does URLSafeSerializerMixin take raw serialized bytes and hand them to the URL-safe encoder?

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/url_safe.py:56–56`

```text
56          json = super().dump_payload(obj)
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/url_safe.py:64–64`

```text
64          base64d = base64_encode(json)
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/encoding.py:25–25`

```text
25      return base64.urlsafe_b64encode(string).rstrip(b"=")
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-f-09 · explain_implementation

Trace the wheel file names from ZipFile inspection to extraction of just the metadata entries.

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:246–246`

```text
246          dist_info = _dist_info_files(zipf)
```

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:247–247`

```text
247          zipf.extractall(path=metadata_directory, members=dist_info)
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-f-18 · explain_implementation

How does a supported Windows title escape reach the OS title setter?

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:391–391`

```text
391  func doTitleSequence(er *bytes.Reader) error {
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:421–421`

```text
421  		title8, err := syscall.UTF16PtrFromString(string(title))
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:423–423`

```text
423  			procSetConsoleTitle.Call(uintptr(unsafe.Pointer(title8)))
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## color-17 · explain_implementation

Trace a call to Fprint through emitting color, writing operands, and resetting attributes.

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:288–288`

```text
288  func (c *Color) Fprint(w io.Writer, a ...interface{}) (n int, err error) {
```

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:294–294`

```text
294  	nn, err := fmt.Fprint(w, a...)
```

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:300–300`

```text
300  	nn, err = c.unsetWriter(w)
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## its-18 · explain_implementation

Trace the timestamp conversion from Base64 text to an integer during unsigning.

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/timed.py:113–113`

```text
113              ts_int = bytes_to_int(base64_decode(ts_bytes))
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/encoding.py:54–54`

```text
54      return _bytes_to_int(bytestr.rjust(8, b"\x00"))[0]
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-f-08 · explain_implementation

How does an unsupported source-distribution operation cross the process boundary?

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:343–343`

```text
343          raise GotUnsupportedOperation(traceback.format_exc())
```

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:387–387`

```text
387              json_out["unsupported"] = True
```

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:421–421`

```text
421                  raise UnsupportedOperation(data.get("traceback", ""))
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-a-05 · explain_project_architecture

Where does the public package re-export URLSafeSerializer from its implementation module?

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/__init__.py:16–16`

```text
16  from .url_safe import URLSafeSerializer as URLSafeSerializer
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/url_safe.py:72–72`

```text
72  class URLSafeSerializer(URLSafeSerializerMixin, Serializer[str]):
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-a-16 · explain_project_architecture

What build constraint separates go-colorable's non-Windows implementation from its Windows adapter?

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_others.go:1–1`

```text
1  //go:build !windows || appengine
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-a-13 · explain_project_architecture

How is per-attribute reset selection represented separately from the Color methods?

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:106–106`

```text
106  var mapResetAttributes map[Attribute]Attribute = map[Attribute]Attribute{
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-a-09 · explain_project_architecture

What enables a hook caller to temporarily install a runner without permanently changing the default?

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:191–191`

```text
191          prev = self._subprocess_runner
```

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:196–196`

```text
196              self._subprocess_runner = prev
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-a-03 · explain_project_architecture

Which narrowly scoped module contains the protocol exception classes for deserialization and signatures?

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/exc.py:7–7`

```text
7  class BadData(Exception):
```

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/exc.py:92–92`

```text
92  class BadPayload(BadData):
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-a-19 · explain_project_architecture

Which Windows structures hold visible console buffer information and cursor state?

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:62–62`

```text
62  type consoleScreenBufferInfo struct {
```

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:70–70`

```text
70  type consoleCursorInfo struct {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## its-03 · locate_symbol

Where is TimestampSigner defined?

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/timed.py:22–22`

```text
22  class TimestampSigner(Signer):
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-l-15 · locate_symbol

Find Color.FprintFunc.

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:382–382`

```text
382  func (c *Color) FprintFunc() func(w io.Writer, a ...interface{}) {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## hooks-04 · locate_symbol

Find the _find_already_built_wheel function.

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_in_process/_in_process.py:251–251`

```text
251  def _find_already_built_wheel(metadata_directory):
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-l-19 · locate_symbol

Where is TestNonColorableBadESC declared?

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_test.go:74–74`

```text
74  func TestNonColorableBadESC(t *testing.T) {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## color-02 · locate_symbol

Find the definition of Color.DisableColor.

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:501–501`

```text
501  func (c *Color) DisableColor() {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-l-05 · locate_symbol

Where can I find the _CompactJSON class?

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/_json.py:7–7`

```text
7  class _CompactJSON:
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-c-09 · teach_concept

What determines the Python executable if the caller supplies no override?

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:168–168`

```text
168              python_executable = sys.executable
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-c-19 · teach_concept

Which two operation codes are accepted for a Windows title sequence?

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:399–399`

```text
399  	if c != '0' && c != '2' {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-c-11 · teach_concept

What changes when EnableColor is called on an individual Color?

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:507–507`

```text
507  func (c *Color) EnableColor() {
```

color · `820c6ebc21b06a3a5328297d556a87f91556e577` · `color.go:508–508`

```text
508  	c.noColor = boolPtr(false)
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## its-08 · teach_concept

How does the timestamp validation branch handle a timestamp in the future?

its · `672971d66a2ef9f85151e53283113f33d642dabd` · `src/itsdangerous/timed.py:148–148`

```text
148              if age < 0:
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-c-06 · teach_concept

What environment is inherited before the quiet subprocess runner applies backend-specific variables?

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:103–103`

```text
103      env = os.environ.copy()
```

hooks · `184c9f56a87ede1276a5b33f5024204adb792cd2` · `src/pyproject_hooks/_impl.py:105–105`

```text
105          env.update(extra_environ)
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |

## v2-c-17 · teach_concept

What indicates that a Windows output file already handles virtual-terminal sequences?

colorable · `8bf39a204f13f0cfcf86ab9b297c3d6e0668e54a` · `colorable_windows.go:110–110`

```text
110  		if r, _, _ := procGetConsoleMode.Call(file.Fd(), uintptr(unsafe.Pointer(&mode))); r != 0 && mode&cENABLE_VIRTUAL_TERMINAL_PROCESSING != 0 {
```

| label correct? (Y/N) | missing evidence? | notes |
| --- | --- | --- |
| | | |
