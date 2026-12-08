# 검색 평가 결과

질문 15개, 정답 근거가 상위 3개 안에 있으면 hit

| 방식 | hit@1 | hit@3 | MRR |
|---|---|---|---|
| bm25 | 0.33 | 0.87 | 0.61 |
| hybrid | 0.53 | 0.87 | 0.69 |

## bm25 질문별 결과

| 질문 | 정답 순위 | 1위 근거 |
|---|---|---|
| BGP가 Active에서 안 올라오고 leaf에 IP가 없어요 | 1 | dc-evpn-lab/docs/troubleshooting.md > 실습 중 겪은 문제와 해결 > 헷갈렸던 개념 (L13-19) |
| Loopback끼리 ping이 -I 없이 실패하는 이유는? | 2 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 설계 포인트 (L33-42) |
| Spine은 같은 AS, Leaf는 다른 AS로 설계한 이유 | 2 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 설계 포인트 (L33-42) |
| route-target을 65000:999로 잘못 넣으면 어떻게 되나요 | 1 | dc-evpn-lab/results/step6-rt.txt > leaf2 RT를 65000:999로 변경 (L1-20) |
| spine1 포트를 내렸을 때 ping 결과와 next-hop 변화 | 10 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 장애 실습 (L68-75) |
| leaf1 eth1 링크가 down되면 경로가 어떻게 바뀌어? | 2 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 배운 점 (L76-83) |
| 10.0.0.12 경로가 ECMP로 두 개 설치됐는지 확인하는 방법 | 3 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 확인 결과 (L56-65) |
| 원격 VTEP 10.0.0.12가 등록됐는지 보려면? | 4 | dc-evpn-lab/results/step4-host-type2.txt > [leaf1] MAC 테이블 (원격 MAC이 leaf2 VTEP 뒤에 있는지) (L14-21) |
| host2 MAC이 remote로 학습됐는지 확인 | 2 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 확인 결과 (L56-65) |
| VXLAN 캡슐화 오버헤드가 몇 바이트였어? | 1 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 확인 결과 (L66-67) |
| spine에서 attribute-unchanged next-hop을 쓰는 이유 | 2 | dc-evpn-lab/docs/troubleshooting.md > 실습 중 겪은 문제와 해결 > 헷갈렸던 개념 (L13-19) |
| leaf1의 BGP neighbor와 VNI 100 route-target 설정 | 1 | dc-evpn-lab/configs/leaf1/frr.conf > frr.conf (L1-43) |
| leaf에 br100과 vxlan100을 만드는 명령은 어디에 있어? | 2 | dc-evpn-lab/docs/troubleshooting.md > 실습 중 겪은 문제와 해결 (L1-10) |
| 랩을 배포하고 정리하는 명령어 | 2 | dc-evpn-lab/docs/troubleshooting.md > 실습 중 겪은 문제와 해결 (L1-10) |
| 실습에서 배운 점이 뭐야? | 1 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 배운 점 (L76-83) |

## hybrid 질문별 결과

| 질문 | 정답 순위 | 1위 근거 |
|---|---|---|
| BGP가 Active에서 안 올라오고 leaf에 IP가 없어요 | 없음 | dc-evpn-lab/results/step2-underlay.txt > [leaf1] BGP 테이블 (10.0.0.12 두 줄 = ECMP 후보) (L30-52) |
| Loopback끼리 ping이 -I 없이 실패하는 이유는? | 4 | dc-evpn-lab/results/step2-underlay.txt > [leaf1] Loopback 간 ping (L62-72) |
| Spine은 같은 AS, Leaf는 다른 AS로 설계한 이유 | 1 | dc-evpn-lab/docs/troubleshooting.md > 실습 중 겪은 문제와 해결 > 헷갈렸던 개념 (L13-19) |
| route-target을 65000:999로 잘못 넣으면 어떻게 되나요 | 1 | dc-evpn-lab/results/step6-rt.txt > leaf2 RT를 65000:999로 변경 (L1-20) |
| spine1 포트를 내렸을 때 ping 결과와 next-hop 변화 | 2 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 장애 실습 (L68-75) |
| leaf1 eth1 링크가 down되면 경로가 어떻게 바뀌어? | 2 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 배운 점 (L76-83) |
| 10.0.0.12 경로가 ECMP로 두 개 설치됐는지 확인하는 방법 | 1 | dc-evpn-lab/results/step2-underlay.txt > [leaf1] RIB (next-hop 2개 = ECMP 설치) (L53-61) |
| 원격 VTEP 10.0.0.12가 등록됐는지 보려면? | 1 | dc-evpn-lab/results/step3-evpn-type3.txt > [leaf1] 원격 VTEP 목록 (L6-25) |
| host2 MAC이 remote로 학습됐는지 확인 | 1 | dc-evpn-lab/results/step4-host-type2.txt > [leaf1] MAC 테이블 (원격 MAC이 leaf2 VTEP 뒤에 있는지) (L14-21) |
| VXLAN 캡슐화 오버헤드가 몇 바이트였어? | 1 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 확인 결과 (L66-67) |
| spine에서 attribute-unchanged next-hop을 쓰는 이유 | 3 | dc-evpn-lab/docs/troubleshooting.md > 실습 중 겪은 문제와 해결 > 헷갈렸던 개념 (L13-19) |
| leaf1의 BGP neighbor와 VNI 100 route-target 설정 | 2 | dc-evpn-lab/results/step2-underlay.txt > [leaf1] BGP 세션 (L1-29) |
| leaf에 br100과 vxlan100을 만드는 명령은 어디에 있어? | 3 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed (L1-6) |
| 랩을 배포하고 정리하는 명령어 | 1 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 실행 방법 (L43-55) |
| 실습에서 배운 점이 뭐야? | 1 | dc-evpn-lab/README.md > EVPN-VXLAN Leaf-Spine 데이터센터 네트워크 Test-Bed > 배운 점 (L76-83) |
