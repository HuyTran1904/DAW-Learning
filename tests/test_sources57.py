from tools.sources57 import locate, allowed, extract, summarize


def test_only_visible_section_text_and_right_host() -> None:
    html=b"<title>Manual</title><script>Time markers</script><style>Marker</style><p>Time <b>stretch</b> mode</p>"
    visible=extract(html)
    assert locate(visible,"Time stretch")=="MATCH"
    assert locate(visible,"time markers")=="MISSING"
    assert locate(visible,"me stretch")=="MISSING"
    assert locate(visible,"")=="MISSING"
    assert allowed("https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/playlist.htm","www.image-line.com")
    for target in ["https://www.image-line.com.other/","https://other.org/","http://www.image-line.com/"]:
        assert not allowed(target,"www.image-line.com")


def test_separate_claims_from_link_check() -> None:
    result=summarize([dict(status=s) for s in ("MATCH","MISSING","BLOCKED","ERROR")])
    assert result["rows"]==4 and result["matched"]==1 and result["readable"]==2
    assert result["entailment"]=="NOT_RUN" and result["training_grants"]==0
