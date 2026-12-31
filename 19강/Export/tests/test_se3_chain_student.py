"""학생 작성 테스트 TODO 틀 (TODO-6).

TODO-6: parametrize 테스트와 경계 테스트를 작성하라.
변환 3종 이상에 왕복 또는 체인 앵커를 학생이 직접
parametrize로 작성하고 케이스 수를 파일 머리말에 명시하라.
경계는 직교 아닌 R 거부, 피벗 0 ValueError, 점군 shape
거부, rank 부족 정규방정식 실패 중 2건 이상.
placeholder skip을 실제 테스트로 교체한다. skip은 PASS가 아니다.

힌트: parametrize에는 변환 목록을, 각 케이스에는 왕복 또는
체인 앵커 assert를 둔다. 경계는 pytest.raises(ValueError)로
거부되는지 확인한다.
관련 슬라이드: S-29(입력 계약), S-30(점·방향 앵커),
S-32(체인 앵커), S-34(왕복 맹점).
"""
import pytest


def test_todo6_parametrize_roundtrip():
    pytest.skip("TODO-6 parametrize 왕복/체인 앵커 테스트 작성")


def test_todo6_boundary():
    pytest.skip("TODO-6 경계 테스트 작성")
