[English](CONTRIBUTING.md) | **Korean**

# MCP-OpenStack-Ops 기여 가이드

버그 보고, 수정, 새 도구, 문서 등 모든 기여를 환영합니다. 이 문서는 기여
절차와 pull request에 필요한 점검을 다룹니다. 기술적인 세부 사항은
[개발 가이드](docs/development.ko.md)를 참고하세요. 저장소 규칙 전체는
[AGENTS.md](AGENTS.md)에 있으며, 코딩 에이전트에도 적용됩니다.

## 이슈 보고

[GitHub issue](https://github.com/call518/MCP-OpenStack-Ops/issues)를 열고
호출한 도구와 action, OpenStack 릴리스, 클라이언트, 반환된 오류를 적어 주세요.

이슈, pull request, 로그에 자격 증명, 토큰, `.env` 내용, 내부 endpoint,
민감한 리소스 데이터를 올리지 마세요. placeholder로 바꿔서 올립니다.

## 준비

Git과 [uv](https://docs.astral.sh/uv/)가 필요합니다.

```bash
git clone https://github.com/<your-account>/MCP-OpenStack-Ops.git
cd MCP-OpenStack-Ops
uv sync --locked --extra dev
uv run pre-commit install
```

`pre-commit install`은 [gitleaks](https://github.com/gitleaks/gitleaks) hook을
켜서 비밀 정보가 들어간 커밋을 막습니다.

## 변경하기

- **코드**: [사용자 지정 도구 추가](docs/development.ko.md#사용자-지정-도구-추가)를
  따릅니다. 읽기는 `get_*` 도구에, 쓰기는 `@conditional_tool`로 등록하는
  `set_*` 도구에 둡니다. `set_*` 도구는 `ALLOW_MODIFY_OPERATIONS=true`일 때만
  등록됩니다. 각 도구의 목적, 파라미터, 제한은 docstring과 파라미터 설명에
  적습니다.
- **테스트**: `tests/`의 단위 테스트를 추가하거나 고칩니다. 단위 테스트는
  클라우드 자격 증명 없이 실행됩니다.
- **서버 지침**: `src/mcp_openstack_ops/server_instructions.md`는 여러 도구에
  걸친 규칙을 바꿀 때만 고치고, 4,096자 미만으로 유지합니다.
- **문서**: README.md와 `docs/`의 모든 문서는 영어 `<name>.md`와 한국어
  `<name>.ko.md`로 존재합니다. 같은 pull request에서 둘 다 고치고, 링크와
  앵커가 열리는지 확인합니다.
- **도구 매핑과 검증 기록**: 도구, action, 파라미터, 동작이 바뀌면
  [OpenStack CLI와 MCP 도구 매핑](README.ko.md#-openstack-cli와-mcp-도구-매핑)과
  [docs/validation.ko.md](docs/validation.ko.md)를 고칩니다.
  live 클라우드에서 확인하지 않은 경로는 **Live unverified**로 표시합니다.
- **CHANGELOG.md**: Git에 두지 않습니다. 릴리스 workflow가
  `scripts/generate_changelog.py`로 Git 기록에서 생성해 각 GitHub Release에
  첨부합니다.

## pull request 전 점검

```bash
uv run python -m pytest -q tests
uv run ruff check .
```

CI는 단위 테스트만 실행하므로 ruff는 직접 실행합니다. 단위 테스트 통과가
실제 클라우드에서 도구가 동작한다는 증거는 아닙니다. 실제로 확인하려면
[live 도구 점검](docs/development.ko.md#live-도구-점검)을 실행하되, 리소스를
만들고 지우므로 폐기해도 되는 테스트 클라우드에서만 실행합니다.

## pull request 열기

1. 저장소를 fork하고 `main`에서 브랜치를 만듭니다
   (`git checkout -b feat/short-description`).
2. Git 기록과 같이 유형 접두어를 붙인 짧은 요약으로 커밋합니다:
   `feat:`, `fix:`, `docs:`, `refactor:`, `style:`, `build:`, `chore:`.
3. 브랜치를 push하고 `main`을 대상으로 pull request를 엽니다.
4. 설명에 무엇을, 왜 바꿨는지와 어떻게 확인했는지, live 클라우드에서
   실행했는지를 적습니다.

## 라이선스

이 프로젝트는 [MIT License](LICENSE)를 따릅니다.
