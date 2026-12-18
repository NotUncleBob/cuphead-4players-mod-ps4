# Cuphead 4P - v1.04.1 - PS4 EU
# Hide diagnostics. P4 uses the green plane in flight and the gold palette on land.
.intel_syntax noprefix
.section .coop,"ax"
    # DEBUG_AssetPrinter.OnGUI only prints asset lists.
    ret
    .balign 16, 0x90
pad_count:
    push rax
    xor edi, edi
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LpadBack
    mov rdi, [rax + 0x38]
    test rdi, rdi
    je .LpadMissing
    xor esi, esi
    call JoystickCount
    jmp .LpadBack
.LpadMissing:
    xor eax, eax
.LpadBack:
    pop rcx
    ret
.section .inputs,"ax"
    jmp setup_inputs
.section .coop,"ax"
setup_inputs:
    # P1 has registered. ReInput and the player dictionary are ready.
    mov rax, [rip + ReInputType]
    mov rax, [rax + 0xa0]
    mov rdi, [rax + 0x20]
    test rdi, rdi
    je no_input
    mov [rsp], rdi
    mov esi, 1
    xor edx, edx
    call LookupPlayer
    mov rcx, [rip + InputsAddMethod]
    mov rdi, rbx
    mov rdx, rax
    mov esi, 1
    call AddInput
    xor edi, edi
    mov esi, 2
    xor edx, edx
    xor ecx, ecx
    call SetPlayer
    mov rdi, [rsp]
    mov esi, 2
    xor edx, edx
    call LookupPlayer
    mov rcx, [rip + InputsAddMethod]
    mov rdi, rbx
    mov rdx, rax
    mov esi, 2
    call AddInput
    xor edi, edi
    mov esi, 3
    xor edx, edx
    xor ecx, ecx
    call SetPlayer
    mov rdi, [rsp]
    mov esi, 3
    xor edx, edx
    call LookupPlayer
    mov rcx, [rip + InputsAddMethod]
    mov rdi, rbx
    mov rdx, rax
    mov esi, 3
    jmp input_tail
.section .clear,"ax"
    jmp reset_inputs
.section .coop,"ax"
reset_inputs:
    xor edi, edi
    mov esi, 3
    xor edx, edx
    xor ecx, ecx
    call SetPlayer
    xor edi, edi
    mov esi, 2
    xor edx, edx
    xor ecx, ecx
    call SetPlayer
    xor edi, edi
    mov esi, 1
    xor edx, edx
    xor ecx, ecx
    pop rbp
    jmp SetPlayer
.section .loadout,"ax"
    test esi, esi
    jz .Lone
    cmp esi, 3
    jbe .Ltwo
    xor eax, eax
    ret
.Lone:
    mov rax, [rdi + 0x10]
    ret
.Ltwo:
    mov rax, [rdi + 0x18]
    ret

.section .stats,"ax"
    jmp choose_extra
.section .coop,"ax"
choose_extra:
    # EAX holds the actual player index. Keep it separate from the equipment slot.
    lea ecx, [rax-2]
    cmp ecx, 1
    ja bad_player
    sub rsp, 0x10
    mov [rsp+8], eax
    mov rdi, [rbx+0x18]
    test rdi, rdi
    je .LregularGear
    mov rcx, [rbx+0x10]
    test rcx, rcx
    je .Lfallback
    cmp dword ptr [rcx+0x1c], 0x5aba36f6
    je .Lfallback
    cmp dword ptr [rdi+0x1c], 0x5aba36f6
    je .Lfallback
    mov rcx, [rip+ManagerType]
    mov rcx, [rcx+0xa0]
    mov rcx, [rcx+0x30]
    test rcx, rcx
    je .Lfallback
    cmp dword ptr [rcx+0x18], eax
    jbe .Lfallback
    cmp word ptr [rcx+0x20], 0
    jne .Lfallback
    mov rdx, [rip+LevelType]
    mov rdx, [rdx+0xa0]
    cmp byte ptr [rdx+0x30], 0
    jne .Lfallback
    mov rdx, [rdx]
    test rdx, rdx
    je .Lfallback
    cmp byte ptr [rdx+0x71], 0
    jne .Lfallback
    cmp byte ptr [rdx+0xc9], 0
    jne .Lfallback
    cmp dword ptr [rdx+0x6c], 1
    ja .Lfallback
    mov rdx, [rdx+0xd8]
    test rdx, rdx
    je .Lfallback
    cmp dword ptr [rdx+0x18], eax
    jbe .Lfallback
    mov [rsp], rdx
    xor edi, edi
    call DLCEnabled
    test al, al
    jne .LcopyGear
.Lfallback:
    # Fall back to the standard character if the Astral Cookie is unavailable.
    cmp dword ptr [rsp+8], 3
    jne .LregularGear
    mov qword ptr [rsp], 0
.LcopyGear:
    mov rdi, [rbx+0x18]
    xor esi, esi
    call CloneLoadout
    test rax, rax
    je .LregularGear
    cmp rax, [rbx+0x18]
    je .LregularGear
    cmp rax, [rbx+0x10]
    je .LregularGear
    mov rdx, [rsp]
    test rdx, rdx
    je .Laccept
    mov ecx, [rsp+8]
    mov dword ptr [rax+0x1c], 0x5aba36f6
    mov byte ptr [rdx+rcx+0x20], 0
.Laccept:
    mov rdi, rax
    mov esi, [rsp+8]
    call apply_equipment
    add rsp, 0x10
    jmp apply_loadout
.LregularGear:
    add rsp, 0x10
    jmp normal_loadout
.section .count,"ax"
    # Use the shared PlayerLoadouts instance when checking the charm.
    mov rdx, [rax + 0x10]
    test rdx, rdx
    je spawn_null
    cmp dword ptr [rdx + 0x1c], 0x5aba36f6
    jne charm_done
    mov rax, [rax + 0x18]
    jmp charm_two
.global choose_count
choose_count:
    mov r12d, 2
    cmp dword ptr [r15 + 0x6c], 1
    ja .Lalloc
    # Battle, non-battle room and platforming all use Level.CreatePlayers.
    # The room category includes the house and both ground and flight lessons.
    cmp dword ptr [r15 + 0x68], 2
    ja .Lalloc
    cmp byte ptr [r15 + 0x70], 0
    je .Lalloc
    mov dword ptr [r15+0xd1], 0
    mov word ptr [r15+0xd5], 0
    mov byte ptr [r15+0xd7], 0
    mov r12d, 4
.Lalloc:
    mov rbx, [rip + PlayerArrayType]
    jmp alloc_start
.section .solo_start,"ax"
    call initial_player
.section .pair_start,"ax"
    call initial_player
.section .spawn,"ax"
    # P1 has initialized the player class. RBX holds Level.players.
    mov edx, [r15 + 0x6c]
    cmp edx, 1
    jne .Lnormal
    # Only the native second player is created here. The two extra
    # players choose their entry positions in create_slot.
    movsd xmm0, qword ptr [r15 + 0x104]
    jmp .Lp2
.Lnormal:
    mov r13, [r15 + 0x80]
    test r13, r13
    je spawn_null
    movsd xmm0, qword ptr [r13 + 0x18]
.Lp2:
    xor edi, edi
    push 1
    pop rsi
    xor ecx, ecx
    call initial_player
    mov [rbx + 0x28], rax
    or byte ptr [r15+0xd7], 2
    jmp spawn_end
.global join_actor
.section .coop,"ax"
join_actor:
    push rdi
    call note_initial_join
    pop rdi
    mov rcx, [rdi]
    mov rsi, [rcx + 0x2b8]
    jmp [rcx + 0x2b0]
.section .lateb,"ax"
late_second:
    # Use the current P1 position for both center points, as in a native join.
    # This prevents a respawn at the start of the level.
    movq [rbp - 0x50], xmm0
    movq [rbp - 0x48], xmm0
    mov r14, [r13 + 0x28]
    mov rdi, r14
    call join_actor
    jmp late_end

.section .retire,"ax"
    mov rbx, [r14+0xb0]
    test rbx, rbx
    je .LleaveP2
    mov qword ptr [rbx+0x28], 0
.LleaveP2:
    mov rdi, [rip + ManagerType]
.section .coop,"ax"
retire_one:
    cmp [rbx + 0x18], esi
    jbe .LskipRetire
    mov rdi, [rbx+rsi*8+0x20]
    test rdi, rdi
    je .LskipRetire
    mov qword ptr [rbx+rsi*8+0x20], 0
    push rsi
    cmp qword ptr [rdi+0x10], 0
    je .Lclear
    mov rax, [rdi]
    mov rdx, [rax+0x298]
    call [rax+0x290]
.Lclear:
    pop rsi
    xor edi, edi
    xor edx, edx
    xor ecx, ecx
    jmp SetPlayer
.LskipRetire:
    ret
extra_intro:
    push rbx
    cmp dword ptr [rbx+0x18], 3
    jb .LintroEnd
    mov rdi, [rbx+0x30]
    test rdi, rdi
    je .Lintro4
    mov rax, [rdi]
    mov rsi, [rax+0x238]
    call [rax+0x230]
.Lintro4:
    cmp dword ptr [rbx+0x18], 4
    jb .LintroEnd
    mov rdi, [rbx+0x38]
    test rdi, rdi
    je .LintroEnd
    mov rax, [rdi]
    mov rsi, [rax+0x238]
    call [rax+0x230]
.LintroEnd:
    pop rbx
    ret
.section .battle,"ax"
    mov rbx, [r14 + 0x28]
    mov rbx, [rbx + 0xb0]
    mov rdi, [rbx + 0x28]
    test rdi, rdi
    je .Lendbattle
    mov rax, [rdi]
    mov rsi, [rax + 0x238]
    call [rax + 0x230]
    call extra_intro
.Lendbattle:
.section .advance,"ax"
    mov rbx, [r14 + 0x20]
    mov rbx, [rbx + 0xb0]
    mov rdi, [rbx + 0x28]
    test rdi, rdi
    je .Lendadvance
    mov rax, [rdi]
    mov rsi, [rax + 0x238]
    call [rax + 0x230]
    call extra_intro
.Lendadvance:
.section .pit,"ax"
    mov esi, 2
    call test_pit
    mov esi, 3
    call test_pit
    mov rdi, [rip + ManagerType]
.section .coop,"ax"
test_pit:
    push rbx
    xor edi, edi
    xor edx, edx
    call GetPlayer
    test rax, rax
    je .LpitEnd
    cmp qword ptr [rax + 0x10], 0
    je .LpitEnd
    mov rsi, rax
    mov rdi, r14
    xor edx, edx
    call PitCheck
.LpitEnd:
    pop rbx
    ret
multi:
    push rbx
    call party_array
    test rax, rax
    je .LcheckNativeMulti
    mov eax, 1
    jmp .LmultiBack
.LcheckNativeMulti:
    mov rax, [rip+ManagerType]
    mov rax, [rax+0xa0]
    cmp byte ptr [rax+8], 0
    jne .LwithSecond
    xor eax, eax
    jmp .LmultiBack
.LwithSecond:
    mov ebx, 2
.LtestExtra:
    xor edi, edi
    mov esi, ebx
    xor edx, edx
    call PlayerAlive
    test al, al
    jne .LmultiBack
    inc ebx
    cmp ebx, 4
    jb .LtestExtra
    xor edi, edi
    xor esi, esi
    call PlayerCount
    cmp eax, 1
    setg al
.LmultiBack:
    pop rbx
    ret
.macro center kind, field, info
.section .\kind,"ax"
    # Keep the original single-player jump to +0x7c.
    call multi
    test al, al
    jne .Lmulti\@
    .org 0x28, 0x90
    # Single player uses the same GetFirst and virtual call.
    xor edi, edi
    xor esi, esi
    call GetFirst
    test rax, rax
    je .Lzero\@
    mov rdi, rax
    mov rcx, [rax]
    mov rsi, [rcx + \info]
    call [rcx + \field]
    jmp .Ldone\@
.Lzero\@:
    xorps xmm0, xmm0
    jmp .Ldone\@
.Lmulti\@:
    xorps xmm0, xmm0
    movaps [rbp - 0x10], xmm0
    mov dword ptr [rbp - 0x14], 0
    mov dword ptr [rbp - 0x18], 0
.Lloop\@:
    xor edi, edi
    mov esi, [rbp - 0x14]
    xor edx, edx
    call PlayerAlive
    test al, al
    je .Lnext\@
    xor edi, edi
    mov esi, [rbp - 0x14]
    xor edx, edx
    call GetPlayer
    test rax, rax
    je .Lnext\@
    mov rdi, rax
    mov rcx, [rax]
    .if \field == 0x210
    cmp dword ptr [rbp - 0x14], 0
    jne .Lother\@
    mov rsi, [rcx + 0x208]
    call [rcx + 0x200]
    jmp .Ladd\@
.Lother\@:
    .endif
    mov rsi, [rcx + \info]
    call [rcx + \field]
.Ladd\@:
    addps xmm0, [rbp - 0x10]
    movaps [rbp - 0x10], xmm0
    inc dword ptr [rbp - 0x18]
.Lnext\@:
    inc dword ptr [rbp - 0x14]
    cmp dword ptr [rbp - 0x14], 4
    jl .Lloop\@
    cmp dword ptr [rbp - 0x18], 0
    je .Lzero\@
    cvtsi2ss xmm1, dword ptr [rbp - 0x18]
    shufps xmm1, xmm1, 0
    movaps xmm0, [rbp - 0x10]
    divps xmm0, xmm1
.Ldone\@:
    .if \field == 0x210
    jmp focus_end
    .else
    jmp center_end
    .endif
.endm
center focus, 0x210, 0x218
center centerxy, 0x200, 0x208

# Skip drawing and input queries in DEBUG_RewiredPrinter.OnGUI.
# Keep the stats and animation entry points separate.
.section .noinfo,"ax"
    ret

# Let the game set the SpriteRenderer color.
.section .airpaint,"ax"
    lea rsi, [rbp-0x30]
    mov rdi, rbx
    call rax
.section .display,"ax"
flight_chalice:
    jmp refresh_chalice
paint_reset:
    jmp rax

# P4 only. Read the inactive Animator reference at level start.
# Leave it disabled and keep no pointers across levels.
custom_frame:
    cmp ebx, 3
    jne frame_chalice
    push r12
    push r13
    mov r12, [r14+0x88]
    test r12, r12
    je .LframeDone
    mov rdi, r12
    xor esi, esi
    call NumberChildren
    cmp eax, 1
    jne .LframeDone
    mov rdi, r12
    xor esi, esi
    xor edx, edx
    call ChildByIndex
    test rax, rax
    je .LframeDone
    mov r12, rax
    mov rdi, r14
    xor esi, esi
    call ActorAnimator
    test rax, rax
    je .LframeDone
    mov r13, rax
    mov rsi, [rip+AnimatorMethod]
    test rsi, rsi
    je .LframeDone
    mov rdi, r12
    call AnimatorOnChild
    test rax, rax
    je .LframeDone
    mov rdi, rax
    xor esi, esi
    call ReadController
    test rax, rax
    je .LframeDone
    mov r12, rax
    mov rdi, r13
    xor esi, esi
    call ReadController
    cmp rax, r12
    je .LframeDone
    test rax, rax
    je .LframeDone
    mov rdi, r13
    mov rsi, r12
    xor edx, edx
    call SetController
.LframeDone:
    pop r13
    pop r12
    jmp frame_chalice

.section .format,"ax"
space:
    push 32
    pop rsi
letter:
    mov rdi, r12
    xor edx, edx
    jmp AddChar
number:
    mov rdi, r12
    xor edx, edx
    jmp AddNumber

# Limit stats and pause queries to live level objects with ID 2 or 3.
# Skip the map and scene transitions.
.section .coop,"ax"
find_extra:
    mov rax, [rip + LevelType]
    test rax, rax
    je .Lmissing
    mov rax, [rax + 0xa0]
    test rax, rax
    je .Lmissing
    mov rax, [rax]
    test rax, rax
    je .Lmissing
    cmp qword ptr [rax + 0x10], 0
    je .Lmissing
    mov rax, [rax + 0xb0]
    test rax, rax
    je .Lmissing
    cmp [rax + 0x18], esi
    jbe .Lmissing
    mov rax, [rax + rsi*8 + 0x20]
    test rax, rax
    je .Lmissing
    cmp qword ptr [rax + 0x10], 0
    je .Lmissing
    cmp [rax + 0x80], esi
    jne .Lmissing
    ret
.Lmissing:
    xor eax, eax
    ret

.section .key,"ax"
    jmp check_pause
.section .coop,"ax"
check_pause:
    # Check P1 and P2 first. For P3 and P4, accept only
    # pause interface actions 8 and 15.
    push rbx
    mov ebx, esi
    call UsualButton
    test al, al
    jne .Lback
    cmp ebx, 8
    je .Ltry
    cmp ebx, 15
    jne .Lno
.Ltry:
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .Lno
    mov esi, 2
    call try_pause
    test al, al
    jne .Lback
    mov esi, 3
    call try_pause
    jmp .Lback
.Lno:
    xor eax, eax
.Lback:
    pop rbx
    ret
try_pause:
    push rsi
    call find_extra
    test rax, rax
    je .Lignore
    mov rdi, rax
    xor esi, esi
    call IsDead
    test al, al
    jne .Lignore
    xor edi, edi
    mov esi, [rsp]
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .Lignore
    mov rdi, rax
    mov esi, ebx
    xor edx, edx
    pop rcx
    jmp Pressed
.Lignore:
    xor eax, eax
    pop rcx
    ret

# LevelHUD.LevelInit attaches and activates the P2 HUD.
# Reuse the inactive prefab the game loads when P2 joins.
.section .hud,"ax"
    mov rdi, r12
    mov rsi, rax
    call mount_ui
    mov rdi, [r12 + 0x68]
    mov rsi, r14
    xor edx, edx
    call InitUI
    # R15 still holds P1. Both routines preserve it.
    # Leave [rbp - 0x30] alone. It holds the incoming RAX here.
    jmp hud_continue
# RDI holds LevelHUD and RSI holds the clone. Return the clone transform.
mount_ui:
    push rbx
    push r14
    push r15
    mov r14, rdi
    mov rbx, rsi
    mov rdi, rbx
    xor esi, esi
    call GameObject
    mov rdi, rax
    mov esi, 1
    xor edx, edx
    call SetActive
    mov rdi, rbx
    xor esi, esi
    call GetTransform
    mov r15, rax
    mov rdi, [r14 + 0x58]
    xor esi, esi
    call GetTransform
    mov rdi, rax
    xor esi, esi
    call Parent
    mov rdi, r15
    mov rsi, rax
    xor edx, edx
    xor ecx, ecx
    call SetParent
    mov rax, r15
    pop r15
    pop r14
    pop rbx
    ret

.section .coop,"ax"
hud_for:
    test rdi, rdi
    je .LskipHUD
    cmp qword ptr [rdi + 0x60], 0
    je .LskipHUD
    push rbx
    push r14
    push r15
    mov r14, rdi
    call find_extra
    test rax, rax
    je .LendHUD
    mov r15, rax
    mov rdx, [rip + TemplateMethod]
    mov rsi, [r14 + 0x60]
    xor edi, edi
    call CloneHUD
    test rax, rax
    je .LendHUD
    mov rbx, rax
    mov rdi, r14
    mov rsi, rax
    call mount_ui
    mov r14, rax
    # Apply the native P2 reflection before anchoring P4 at the top.
    sub rsp, 16
    movabs rax, 0x3f80000000000000
    cmp dword ptr [r15 + 0x80], 3
    jne .Lanchor
    mov rdi, rbx
    xor esi, esi
    call SetupRight
    movabs rax, 0x3f8000003f800000
.Lanchor:
    mov [rsp], rax
    mov rdi, r14
    movq xmm0, rax
    xor esi, esi
    call AnchorMin
    mov rdi, r14
    movq xmm0, [rsp]
    xor esi, esi
    call AnchorMax
    add rsp, 16
    mov rdi, r14
    movabs rax, 0xc240000000000000
    movq xmm0, rax
    xor esi, esi
    call SetPosition
    mov rdi, rbx
    mov rsi, r15
    xor edx, edx
    call InitUI
.LendHUD:
    pop r15
    pop r14
    pop rbx
.LskipHUD:
    ret
# Keep health and card subscriptions. The weapon switch indicator writes
# to a save slot that does not exist for P3.
.section .sub,"ax"
    jmp subscribe
.section .notify,"ax"
    jmp check_message
.section .hud,"ax"
subscribe:
    cmp dword ptr [r12 + 0x80], 2
    jae init_health
    mov rdi, r12
    xor esi, esi
    jmp normal_weapon
check_message:
    mov r15, rax
    cmp dword ptr [r12 + 0x80], 2
    jae no_message
    test r13b, r13b
    jmp normal_message
# Orient the P3 cards to the left. Preserve the player ID
# and the events that supply the card values.
.section .card,"ax"
    jmp card_side
.section .charge,"ax"
    jmp charge_side
.section .hud,"ax"
charge_side:
    mov eax, [rax + 0x80]
    cmp eax, 1
    je right_side
    cmp eax, 3
    je right_side
    ja card_next
    jmp charge_left
# Remove each HUD with its actor. Keep references independent of P2.
.section .refresh,"ax"
    jmp refresh_ui
.section .coop,"ax"
refresh_ui:
    mov rbx, [r15 + 0x90]
    test rbx, rbx
    je .LnormalHUD
    mov esi, [rbx + 0x80]
    cmp esi, 2
    jb .LnormalHUD
    call find_extra
    cmp rax, rbx
    je refresh_done
    mov rdi, r15
    xor esi, esi
    call GameObject
    mov rsi, rax
    xor edi, edi
    xor edx, edx
    call DestroyObject
    jmp refresh_done
.LnormalHUD:
    mov rbx, [r15 + 0x80]
    jmp refresh_normal
card_side:
    cmp ebx, 3
    je right_card
    cmp ebx, 2
    jne .LkeepCard
    xor ebx, ebx
.LkeepCard:
    test ebx, ebx
    jne card_skip
    jmp card_left

# In flight, respect the P1/P2 swap and the active P3 charm.
.section .planeid,"ax"
    jmp pick_airframe
.section .active,"ax"
    jmp active_plane
.section .airintro,"ax"
    jmp air_intro_side
.section .airweapon,"ax"
    call bombs
.section .airtint,"ax"
    call tint_start
.section .airrender,"ax"
    call remember_plane
.section .resetplane,"ax"
    call restore_color
.section .reviveplane,"ax"
    call restore_color
.section .coop,"ax"
pick_airframe:
    cmp ebx, 2
    jb .LnormalPlane
    test al, al
    jne custom_frame
    jmp frame_mug
.LnormalPlane:
    cmp ebx, 1
    jne frame_p1
    jmp frame_p2
active_plane:
    cmp byte ptr [rax+0x84], 0
    jne active_chalice
    mov rcx, [rbx+0x70]
    cmp dword ptr [rcx+0x80], 2
    jae active_mug
    jmp active_regular
air_intro_side:
    cmp dword ptr [rax+0x80], 1
    ja intro_mug
    je intro_second
    jmp intro_first
bombs:
    # Check both inventories for unlocked plane bombs.
    lea eax, [rsi-2]
    cmp eax, 1
    ja .Lkeep
    mov esi, 0x7ffffffe
.Lkeep:
    jmp IsUnlocked
tint_start:
    push r14
    mov rdi, r14
    call tint_plane
    pop r14
    mov rdi, [r14+0x70]
    test rdi, rdi
    ret
remember_plane:
    mov [r15+0x108], rax
    mov rdi, r15
    jmp tint_plane
tint_plane:
    mov rsi, [rdi+0x70]
    mov rdi, [rdi+0x108]
    test rdi, rdi
    je .LnoColor
    cmp qword ptr [rdi+0x10], 0
    je .LnoColor
    test rsi, rsi
    je .LnoColor
    cmp dword ptr [rsi+0x80], 2
    jb .LnoColor
    mov rax, [rsi+0x68]
    test rax, rax
    je .LnoColor
    cmp byte ptr [rax+0x84], 0
    jne flight_chalice
    cmp dword ptr [rsi+0x80], 3
    jne .LnoColor
    movabs rax, 0x3f8000003ecccccd
    movq xmm0, rax
    movabs rax, 0x3f8000003f400000
    movq xmm1, rax
    xor esi, esi
    jmp Tint
.LnoColor:
    ret
restore_color:
    lea rsi, [rbp-0x30]
    mov rdi, rbx
    mov rcx, [r14+0x70]
    test rcx, rcx
    je .LnativeColor
    mov rdx, [rcx+0x68]
    test rdx, rdx
    je .LnativeColor
    cmp byte ptr [rdx+0x84], 0
    jne .LrestoreChalice
    cmp dword ptr [rcx+0x80], 3
    jne .LnativeColor
    mov dword ptr [rsi], 0x3ecccccd
    mov dword ptr [rsi+4], 0x3f800000
    mov dword ptr [rsi+8], 0x3f400000
.LnativeColor:
    jmp rax
.LrestoreChalice:
    push rbx
    call paint_reset
    pop rdi
    # Keep the shared routines at their existing addresses.
    .byte 0x66, 0x90
    mov rsi, [r14+0x70]
    jmp refresh_chalice
# Start runs for each controller, including mid-level joins.
# Keep the shared material and menu setting for P1 and P2.
.section .groundmat,"ax"
    mov rbx, rax
    mov rdi, rax
    mov rsi, [r12+0x70]
    call get_material_for_player
.section .airmat,"ax"
    mov rbx, rax
    mov rdi, rax
    mov rsi, [r14+0x70]
    call get_material_for_player
.section .groundgold,"ax"
    mov rdi, [r12+0x70]
    call filter_for_player
.section .airgold,"ax"
    mov rdi, [r14+0x70]
    call filter_for_player
.section .showchalice,"ax"
    call remember_chalice
.section .coop,"ax"
get_material_for_player:
    mov rcx, rsi
    xor esi, esi
    test rcx, rcx
    je SharedMaterial
    mov ecx, [rcx+0x80]
    sub ecx, 2
    cmp ecx, 1
    ja SharedMaterial
    jmp PrivateMaterial
filter_for_player:
    pxor xmm0, xmm0
    test rdi, rdi
    je .LuserFilter
    cmp dword ptr [rdi+0x80], 2
    je .Lplain
    cmp dword ptr [rdi+0x80], 3
    je .Lgold
.LuserFilter:
    cmp ebx, 3
    jne .Lplain
.Lgold:
    mov eax, 0x3f800000
    movd xmm0, eax
.Lplain:
    ret
remember_chalice:
    mov [r14+0x168], rax
    jmp dress_chalice
refresh_chalice:
    # Apply the native parameter on activation or color restoration.
    test rsi, rsi
    je .LdoneGold
    mov ecx, [rsi+0x80]
    sub ecx, 2
    cmp ecx, 1
    ja .LdoneGold
    test rdi, rdi
    je .LdoneGold
    cmp qword ptr [rdi+0x10], 0
    je .LdoneGold
    cmp byte ptr [rip+RecolorReady], 0
    je .LdoneGold
    cmp qword ptr [rip+RecolorName], 0
    je .LdoneGold
    push rcx
    xor esi, esi
    call PrivateMaterial
    pop rcx
    test rax, rax
    je .LdoneGold
    mov rdi, rax
    mov rsi, [rip+RecolorName]
    xor edx, edx
    pxor xmm0, xmm0
    test ecx, ecx
    je MaterialFloat
    mov eax, 0x3f800000
    movd xmm0, eax
    jmp MaterialFloat
.LdoneGold:
    ret

# Only the extra UserProfileDisplay rows use slots 2 and 3 without switchPromptRoot.
# Keep the native Update for the save selector and original profiles.
.section .profiles,"ax"
    jmp profile_update

.section .coop,"ax"
profile_update:
    cmp dword ptr [rdi+0x60], 2
    jb .LprofileNative
    cmp dword ptr [rdi+0x60], 3
    ja .LprofileNative
    cmp qword ptr [rdi+0x70], 0
    je .LprofileExtra
.LprofileNative:
    push rbp
    mov rbp, rsp
    push r15
    jmp ProfileContinue

.LprofileExtra:
    push rbx
    push r14
    push r15
    mov r14, rdi
    mov rbx, [r14+0x68]
    test rbx, rbx
    je .LprofileDone
    cmp qword ptr [rbx+0x10], 0
    je .LprofileDone
    mov esi, [r14+0x60]
    call find_extra
    test rax, rax
    jne .LprofileLevel
    # The map has its own roster. Use the same membership checks as
    # the map pause buttons. Never read level-only prompts on the map.
    call map_members
    mov ecx, [r14+0x60]
    bt eax, ecx
    jnc .LprofileHide
    jmp .LprofileName
.LprofileLevel:
    # Dead actors still belong to the group. OnlineInterfacePlayStation4.GetUser
    # accepts only profile indices 0 and 1.
    mov esi, [r14+0x60]
    call profile_prompt
    test rax, rax
    jne .LprofileHasName
.LprofileName:
    mov esi, [r14+0x60]
    call name_for_pad
    test rax, rax
    je .LprofileFallback
    cmp dword ptr [rax+0x10], 0
    jg .LprofileHasName
.LprofileFallback:
    # The new row roots are named P3 and P4.
    mov rdi, rbx
    xor esi, esi
    call ReadName
.LprofileHasName:
    test rax, rax
    je .LprofileHide
    mov r15, rax
    mov rdi, [r14+0x58]
    test rdi, rdi
    je .LprofileHide
    cmp qword ptr [rdi+0x10], 0
    je .LprofileHide
    # Use the same virtual calls as UserProfileDisplay.Update for GamerTag.
    mov rax, [rdi]
    mov rsi, [rax+0x598]
    call [rax+0x590]
    mov rsi, rax
    mov rdx, r15
    xor edi, edi
    xor ecx, ecx
    call EqualNames
    test al, al
    jne .LprofileVisibility
    mov rdi, [r14+0x58]
    mov rax, [rdi]
    mov rsi, r15
    mov rdx, [rax+0x5a8]
    call [rax+0x5a0]
.LprofileVisibility:
    mov rdi, rbx
    xor esi, esi
    call SelfActive
    test al, al
    jne .LprofileDone
    # Awake disables the portrait and the root separately. The row Image
    # owns its sprite independently of the flight costume.
    mov rdi, [r14+0x50]
    test rdi, rdi
    je .LprofileDone
    cmp qword ptr [rdi+0x10], 0
    je .LprofileDone
    xor esi, esi
    call ComponentObject
    test rax, rax
    je .LprofileDone
    mov rdi, rax
    mov esi, 1
    xor edx, edx
    call SetObjectActive
    mov esi, 1
    jmp .LprofileToggle
.LprofileHide:
    mov rdi, rbx
    xor esi, esi
    call SelfActive
    test al, al
    je .LprofileDone
    xor esi, esi
.LprofileToggle:
    mov rdi, rbx
    xor edx, edx
    call SetObjectActive
.LprofileDone:
    pop r15
    pop r14
    pop rbx
    ret

# Follow the PlayerManager.Update mapping. Look up the Rewired controller
# for this player and use its systemId instead of the player ordinal.
name_for_pad:
    push rbx
    xor edi, edi
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LnameUnknown
    mov rbx, [rax+0x38]
    test rbx, rbx
    je .LnameUnknown
    cmp qword ptr [rbx+0x10], 0
    je .LnameUnknown
    mov rdi, rbx
    xor esi, esi
    call JoystickCount
    test eax, eax
    jle .LnameUnknown
    mov rdi, rbx
    xor esi, esi
    call PlayerJoysticks
    test rax, rax
    je .LnameUnknown
    mov rbx, rax
    mov rax, [rbx]
    mov rsi, [rip+JoystickListType]
    test rsi, rsi
    je .LnameUnknown
    movzx ecx, word ptr [rax+0x102]
    test ecx, ecx
    je .LnameUnknown
    mov rdx, [rax+0x98]
    test rdx, rdx
    je .LnameUnknown
.LnameMatch:
    cmp [rdx], rsi
    je .LnameFound
    add rdx, 16
    dec ecx
    jne .LnameMatch
    jmp .LnameUnknown
.LnameFound:
    mov ecx, [rdx+8]
    add ecx, 3
    shl rcx, 4
    lea rcx, [rax+rcx+0x110]
    mov rdi, rbx
    xor esi, esi
    mov rdx, [rcx+8]
    call [rcx]
    test rax, rax
    je .LnameUnknown
    cmp qword ptr [rax+0xe8], 0
    je .LnameUnknown
    mov rdi, rax
    xor esi, esi
    call JoystickSystemId
    test dl, dl
    je .LnameUnknown
    cmp eax, -1
    je .LnameUnknown
    # PS4Input.GetUsersDetails returns LoggedInUser by address.
    # The name is at +0x10 in the headerless structure.
    sub rsp, 64
    mov edx, eax
    mov rdi, rsp
    xor esi, esi
    xor ecx, ecx
    call PadDetails
    mov rax, [rsp+0x10]
    add rsp, 64
    pop rbx
    ret
.LnameUnknown:
    xor eax, eax
    pop rbx
    ret

# Helpers for controller input, respawns and slot selection.
.section .survive,"ax"
.Lstarting:
.set .Lsurvived, .Lstarting + 0x55
.set .Lnull, .Lstarting + 0x84
    mov rax, [rbx + 0xb0]
    test rax, rax
    je .Lnull
    mov ecx, [rax + 0x18]
.Lalive:
    dec ecx
    js .Llose
    mov [rbp - 0xc], ecx
    mov rdi, [rax + rcx*8 + 0x20]
    test rdi, rdi
    je .Lnext
    cmp qword ptr [rdi + 0x10], 0
    je .Lnext
    xor esi, esi
    call IsDead
    test al, al
    je .Lsurvived
.Lnext:
    mov ecx, [rbp - 0xc]
    mov rax, [rbx + 0xb0]
    jmp .Lalive
.Llose:

.section .choose,"ax"
    jmp choose_count

.section .capacity1,"ax"
    mov esi, r12d

.section .capacity2,"ax"
    mov esi, r12d

.section .mapthird,"ax"
    xor edi, edi
    mov esi, ebx
    xor edx, edx
    call GetPlayerInput
    mov [r14 + 0x60], rax
    cmp ebx, 2
    jb .Lready
    test rax, rax
    je .Lready
    mov rbx, rax
    mov rdi, rax
    mov esi, 1
    xor edx, edx
    call Playing
    mov rbx, [rbx + 0x38]
    test rbx, rbx
    je .Lready
    mov rbx, [rbx + 0x30]
    test rbx, rbx
    je .Lready
    mov rdi, rbx
    mov esi, 2
    xor edx, edx
    call DefaultJoysticks
    mov rdi, rbx
    mov esi, 1
    mov edx, 2
    xor ecx, ecx
    call EnableJoysticks
.Lready:
    pop rbx
    pop r14
    pop rbp
    ret

# DEBUG_RewiredPrinter marks a physical button press with an asterisk.
.macro putchar n
    mov rdi, r12
    mov esi, \n
    xor edx, edx
    call AddChar
.endm
.macro putnum
    mov rdi, r12
    xor edx, edx
    call AddNumber
.endm

.section .padstate,"ax"
    mov rdi, rbx
    xor esi, esi
    call RawButton
    test al, al
    mov esi, 45
    je .LnoButton
    mov esi, 42
.LnoButton:
    mov rdi, r12
    xor edx, edx
    call AddChar
    putchar 32
    mov rdi, r12
    mov rsi, [rbx + 0x20]
    xor edx, edx
    call AddText
    putchar 35
    mov esi, [rbx + 0x10]
    putnum
    putchar 10
    jmp padEnd

# Let the game finish its native P2 join independently.
.section .latea,"ax"
    test rax, rax
    je late_null
    mov [r13 + 0x28], rax
    mov rdi, [r13 + 0x20]
    test rdi, rdi
    je late_null
    mov rax, [rdi]
    mov rsi, [rax + 0x208]
    call [rax + 0x200]
    jmp late_second


.section .box,"ax"
    jmp move_box

.section .ex,"ax"
move_box:
    xor edi, edi
    call ScreenHeight
    shr eax, 3
    pxor xmm0, xmm0
    cvtsi2ss xmm0, eax
    pslldq xmm0, 4
    movups xmm1, [rip + BoxSize]
    mov rsi, rbx
    jmp print_box

.section .fallback,"ax"

    mov rax, [r15 + 0xd8]
    cmp byte ptr [rax + 0x22], 0
    jne Animation
    xor eax, eax
    ret

.section .tick,"ax"
    jmp finish_level_update

.section .protect,"ax"
    call protected_create

.section .recheck,"ax"
    mov byte ptr [r14 + 0x114], 1

.section .roster,"ax"
# All calls are made from the level's own frame callback on the game thread.
# Level + 0xd1..0xd7 is padding after Started and before BlockChaliceCharm.
# Each extra slot has a connection flag, a reserved byte and a join cooldown.
# The reserved bytes at 0xd2 and 0xd5 track a removal prompt and its visibility.
# No managed pointers are stored in this padding.
finish_level_update:
    mov rdi, rbx
    call level_tick
    add rsp, 8
    pop rbx
    pop rbp
    ret

.global level_tick
level_tick:
    push rbx
    mov rbx, rdi
    cmp byte ptr [rbx+0xd0], 0
    je .LtickReturn
    cmp byte ptr [rbx+0xf0], 0
    jne .LtickReturn
    cmp byte ptr [rbx+0x70], 0
    je .LtickReturn
    mov rax, [rbx+0xb0]
    test rax, rax
    je .LtickReturn
    cmp dword ptr [rax+0x18], 4
    jne .LtickReturn
    mov rax, [rbx+0xd8]
    test rax, rax
    je .LtickReturn
    cmp dword ptr [rax+0x18], 4
    jne .LtickReturn
    mov rax, [rbx+0xa8]
    test rax, rax
    je .LtickReturn
    cmp qword ptr [rax+0x60], 0
    je .LtickReturn
    xor edi, edi
    call IsPaused
    test al, al
    jne .LtickReturn
    mov byte ptr [rbx+0xd2], 0
    mov byte ptr [rbx+0xd5], 0
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LtickReturn
    mov rdi, rbx
    mov esi, 2
    call update_slot
    mov rdi, rbx
    mov esi, 3
    call update_slot
    # Bit zero is unused by the join and HP flags for slots 1 through 3.
    # Close the initial formation window even if a pad was disconnected.
    or byte ptr [rbx+0xd7], 1
.LtickReturn:
    pop rbx
    ret

.global update_slot
update_slot:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov r15, rdi
    mov r12d, esi
    mov r13, [r15+0xb0]
    lea rax, [r12+r12*2]
    lea r14, [r15+rax+0xcb]
    cmp byte ptr [r14+2], 0
    je .LpollController
    dec byte ptr [r14+2]
.LpollController:
    xor edi, edi
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .Lunplugged
    mov rbx, rax
    mov rdi, [rbx+0x38]
    test rdi, rdi
    je .Lunplugged
    xor esi, esi
    call JoystickCount
    test eax, eax
    jle .Lunplugged
    cmp byte ptr [r14], 0
    jne .Lassigned
    mov rdi, rbx
    call enable_join_input
    test al, al
    je .LslotDone
    mov byte ptr [r14], 1
.Lassigned:
    cmp byte ptr [r14+2], 0
    jne .LslotDone
    mov rax, [r13+r12*8+0x20]
    test rax, rax
    je .LrequestJoin
    jmp .LslotDone
.Lunplugged:
    mov byte ptr [r14], 0
    jmp .LslotDone
.LrequestJoin:
    # Restore only a returning volunteer with a connected controller.
    mov rax, [rip+ManagerType]
    mov rax, [rax+0xa0]
    movzx edx, byte ptr [rax+0x2d]
    movzx eax, byte ptr [r15+0xd7]
    not eax
    and eax, edx
    bt eax, r12d
    jc .LoptedIn
    mov rdi, rbx
    mov esi, 2
    xor edx, edx
    call Pressed
    test al, al
    je .LslotDone
.LoptedIn:
    mov rdi, r15
    mov esi, r12d
    call create_slot
    test al, al
    je .LslotDone
    mov rdx, [rip+ManagerType]
    mov rdx, [rdx+0xa0]
    mov ecx, r12d
    mov eax, 1
    shl eax, cl
    or byte ptr [rdx+0x2d], al
    mov byte ptr [r14+2], 60
.LslotDone:
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret

# Rewired maps may be disabled until the first PlayerInput.Init.
enable_join_input:
    push rbx
    mov rbx, rdi
    mov esi, 1
    xor edx, edx
    call Playing
    mov rbx, [rbx+0x38]
    test rbx, rbx
    je .LnoMaps
    mov rbx, [rbx+0x30]
    test rbx, rbx
    je .LnoMaps
    mov rdi, rbx
    mov esi, 2
    xor edx, edx
    call DefaultJoysticks
    mov rdi, rbx
    mov esi, 1
    mov edx, 2
    xor ecx, ecx
    call EnableJoysticks
    mov eax, 1
    pop rbx
    ret
.LnoMaps:
    xor eax, eax
    pop rbx
    ret

.global leave_slot
leave_slot:
    push rbx
    push r14
    push r15
    mov r15, rdi
    mov r14d, esi
    mov rbx, [r15+0xb0]
    mov rdi, [rbx+r14*8+0x20]
    test rdi, rdi
    je .LleaveDone
    cmp qword ptr [rdi+0x10], 0
    je .LleaveDone
    xor esi, esi
    call IsDead
    test al, al
    jne .LleaveDone
    mov esi, r14d
    call retire_one
    mov rdx, [rip+ManagerType]
    mov rdx, [rdx+0xa0]
    mov ecx, r14d
    mov eax, 1
    shl eax, cl
    not eax
    and byte ptr [rdx+0x2d], al
    mov byte ptr [r15+0x114], 1
    mov dword ptr [r15+0x110], 0
.LleaveDone:
    pop r15
    pop r14
    pop rbx
    ret

# Return the first living actor on this level, skipping gaps and dead actors.
.global living_anchor
living_anchor:
    push rbx
    push r14
    push r15
    mov rbx, rdi
    xor r14d, r14d
.LanchorLoop:
    cmp r14d, [rbx+0x18]
    jae .LnoAnchor
    mov r15, [rbx+r14*8+0x20]
    inc r14d
    test r15, r15
    je .LanchorLoop
    cmp qword ptr [r15+0x10], 0
    je .LanchorLoop
    mov rdi, r15
    xor esi, esi
    call IsDead
    test al, al
    jne .LanchorLoop
    mov rax, r15
    jmp .LanchorBack
.LnoAnchor:
    xor eax, eax
.LanchorBack:
    pop r15
    pop r14
    pop rbx
    ret

.global create_slot
create_slot:
    push rbx
    push r12
    push r13
    push r14
    push r15
    sub rsp, 16
    mov r15, rdi
    mov r12d, esi
    mov r13, [r15+0xb0]
    cmp qword ptr [r13+r12*8+0x20], 0
    jne .LjoinFailed
    mov rdi, r13
    call living_anchor
    test rax, rax
    je .LjoinFailed
    mov r14, rax
    mov rdi, rax
    mov rax, [rdi]
    mov rsi, [rax+0x208]
    call [rax+0x200]
    # Keep the living anchor's depth, and its XY for all late joins.
    test byte ptr [r15+0xd7], 1
    jne .LkeepJoinPosition
    cmp dword ptr [r15+0x6c], 1
    je .LflightEntry
    mov esi, r12d
    call ground_position
    jmp .LkeepJoinPosition
.LflightEntry:
    # P1 and P2 have diagonally opposite entry points in flight. Use
    # the remaining corners from the same stage for the two Chalices.
    movq xmm2, qword ptr [r15+0xf8]
    movq xmm3, qword ptr [r15+0x104]
    movaps xmm4, xmm2
    cmpordps xmm4, xmm3
    movmskps eax, xmm4
    and eax, 3
    cmp eax, 3
    jne .LkeepJoinPosition
    movaps xmm4, xmm2
    cmpeqps xmm4, xmm3
    movmskps eax, xmm4
    test al, 3
    jne .LkeepJoinPosition
    cmp r12d, 3
    je .LfourthCorner
    movss xmm2, xmm3
    movaps xmm0, xmm2
    jmp .LkeepJoinPosition
.LfourthCorner:
    movss xmm3, xmm2
    movaps xmm0, xmm3
.LkeepJoinPosition:
    movq [rsp], xmm0
    movss [rsp+8], xmm1
    mov rax, [r15+0xd8]
    mov byte ptr [rax+r12+0x20], 1
    mov edx, [r15+0x6c]
    mov esi, r12d
    call protected_create
    test rax, rax
    je .LjoinFailed
    mov [r13+r12*8+0x20], rax
    mov rdi, rax
    movq xmm0, [rsp]
    movss xmm1, [rsp+8]
    call join_actor
    mov rdi, [r15+0xa8]
    mov esi, r12d
    call hud_for
    mov eax, 1
    jmp .LjoinBack
.LjoinFailed:
    xor eax, eax
.LjoinBack:
    add rsp, 16
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret

# R13 is Level.players in both callers. Preserve all live companion names
# across Awake, including when native P2 joins after either extra actor.
.global protected_create
protected_create:
    push rbx
    push r12
    push r14
    sub rsp, 64
    mov [rsp+32], esi
    mov [rsp+36], edx
    movq [rsp+40], xmm0
    xorps xmm0, xmm0
    movups [rsp], xmm0
    movups [rsp+16], xmm0
    mov rdi, [r13+0x20]
    test rdi, rdi
    je .LcreateAbort
    cmp qword ptr [rdi+0x10], 0
    je .LcreateAbort
    xor esi, esi
    call ReadName
    test rax, rax
    je .LcreateAbort
    mov r12, rax
    mov ebx, 1
.LprotectLoop:
    cmp ebx, [r13+0x18]
    jae .LbuildActor
    cmp ebx, 4
    jae .LbuildActor
    mov r14, [r13+rbx*8+0x20]
    test r14, r14
    je .LprotectNext
    cmp qword ptr [r14+0x10], 0
    je .LprotectNext
    mov rdi, r14
    xor esi, esi
    call ReadName
    test rax, rax
    je .LcreateAbort
    mov [rsp+rbx*8], rax
    mov rdi, r14
    mov rsi, r12
    xor edx, edx
    call WriteName
.LprotectNext:
    inc ebx
    jmp .LprotectLoop
.LbuildActor:
    xor edi, edi
    mov esi, [rsp+32]
    mov edx, [rsp+36]
    xor ecx, ecx
    movq xmm0, [rsp+40]
    call CreatePlayer
    mov r12, rax
    jmp .LrestoreNames
.LcreateAbort:
    xor r12d, r12d
.LrestoreNames:
    mov ebx, 3
.LrestoreOne:
    mov rsi, [rsp+rbx*8]
    test rsi, rsi
    je .LrestoreNext
    mov rdi, [r13+rbx*8+0x20]
    test rdi, rdi
    je .LrestoreNext
    xor edx, edx
    call WriteName
.LrestoreNext:
    dec ebx
    jne .LrestoreOne
    mov rax, r12
    add rsp, 64
    pop r14
    pop r12
    pop rbx
    ret

.section .entryhp,"ax"
    call set_join_hp
.section .roster,"ax"
# Two flags per companion in Level padding. Bits 1..3 record participation,
# bits 5..7 mark a pending first join, and bit 0 closes flight formation.
.global note_initial_join
note_initial_join:
    mov ecx, [rdi+0x80]
    lea edx, [rcx-1]
    cmp edx, 2
    ja .LnoNew
    mov rdx, [rip+LevelType]
    mov rdx, [rdx+0xa0]
    mov rdx, [rdx]
    test rdx, rdx
    je .LnoNew
    mov r8, [rdx+0xb0]
    test r8, r8
    je .LnoNew
    cmp dword ptr [r8+0x18], 4
    jne .LnoNew
    cmp [r8+rcx*8+0x20], rdi
    jne .LnoNew
    mov eax, 1
    shl eax, cl
    test [rdx+0xd7], al
    jne .Lrepeat
    or [rdx+0xd7], al
    shl al, 4
    or [rdx+0xd7], al
    ret
.Lrepeat:
    shl al, 4
    not al
    and [rdx+0xd7], al
.LnoNew:
    ret

.global set_join_hp
set_join_hp:
    mov dword ptr [rbx+0x74], 1
    mov rdx, [rip+LevelType]
    test rdx, rdx
    je .LhpEnd
    mov rdx, [rdx+0xa0]
    test rdx, rdx
    je .LhpEnd
    mov rdx, [rdx]
    test rdx, rdx
    je .LhpEnd
    test byte ptr [rdx+0xd7], 0xe0
    je .LhpEnd
    mov r8, [rdx+0xb0]
    test r8, r8
    je .LhpEnd
    cmp dword ptr [r8+0x18], 4
    jne .LhpEnd
    mov ecx, 3
.LhpLoop:
    mov rdi, [r8+rcx*8+0x20]
    test rdi, rdi
    je .LhpNext
    cmp [rdi+0x68], rbx
    jne .LhpNext
    mov eax, 16
    shl eax, cl
    test [rdx+0xd7], al
    je .LhpEnd
    not al
    and [rdx+0xd7], al
    mov eax, [rbx+0x70]
    lea ecx, [rax-1]
    cmp ecx, 8
    ja .LhpEnd
    mov [rbx+0x74], eax
    ret
.LhpNext:
    dec ecx
    jne .LhpLoop
.LhpEnd:
    ret

.section .pausekeys,"ax"
    jmp pause_dispatch
.section .roster,"ax"
pause_dispatch:
    call pause_shortcuts
    test al, al
    jne PauseReturn
    mov rdi, [rip+PauseContext]
    jmp PauseContinue

# Use the active level menu and the independent controller assignments.
.global pause_shortcuts
pause_shortcuts:
    push rbx
    push r14
    push r15
    mov rax, [rip+LevelType]
    test rax, rax
    je .LpauseNo
    mov rax, [rax+0xa0]
    test rax, rax
    je .LpauseNo
    mov r15, [rax]
    test r15, r15
    je .LpauseNo
    cmp qword ptr [r15+0x10], 0
    je .LpauseNo
    cmp byte ptr [r15+0xd0], 0
    je .LpauseNo
    cmp byte ptr [r15+0xf0], 0
    jne .LpauseNo
    mov rax, [r15+0xb0]
    test rax, rax
    je .LpauseNo
    cmp dword ptr [rax+0x18], 4
    jne .LpauseNo
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LpauseNo
    mov esi, 2
    call gear_keys
    mov esi, 3
    call gear_keys
    mov rdi, rbx
    mov rsi, r15
    call handle_menu
    jmp .LpauseDone
.LpauseNo:
    xor eax, eax
.LpauseDone:
    pop r15
    pop r14
    pop rbx
    ret


.section .equip0,"ax"
    jmp gear_read_0
.section .roster,"ax"
# LevelPlayerWeaponManager.LevelInit
gear_read_0:
    cmp ecx, 3
    ja Gear0Invalid
    test ecx, ecx
    je Gear0One
    cmp ecx, 1
    je Gear0Two
    mov rdx, [rdi+0x68]
    test rdx, rdx
    je Gear0Two
    cmp qword ptr [rdx+0xc0], 0
    je Gear0Two
    lea rax, [rdx+0xc0]
    jmp Gear0End

.section .equip1,"ax"
    jmp gear_read_1
.section .roster,"ax"
# LevelPlayerWeaponManager.HandleWeaponSwitch
gear_read_1:
    cmp ecx, 3
    ja Gear1Invalid
    test ecx, ecx
    je Gear1One
    cmp ecx, 1
    je Gear1Two
    mov rdx, [rdi+0x68]
    test rdx, rdx
    je Gear1Two
    cmp qword ptr [rdx+0xc0], 0
    je Gear1Two
    lea rax, [rdx+0xc0]
    jmp Gear1End

.section .equip2,"ax"
    jmp gear_read_2
.section .roster,"ax"
# LevelPlayerWeaponManager.HandleWeaponFiring (1)
gear_read_2:
    cmp ecx, 3
    ja Gear2Invalid
    test ecx, ecx
    je Gear2One
    cmp ecx, 1
    je Gear2Two
    mov rdx, [rdi+0x68]
    test rdx, rdx
    je Gear2Two
    cmp qword ptr [rdx+0xc0], 0
    je Gear2Two
    lea rax, [rdx+0xc0]
    jmp Gear2End

.section .equip3,"ax"
    jmp gear_read_3
.section .roster,"ax"
# LevelPlayerWeaponManager.HandleWeaponFiring (2)
gear_read_3:
    cmp ecx, 3
    ja Gear3Invalid
    test ecx, ecx
    je Gear3One
    cmp ecx, 1
    je Gear3Two
    mov rdx, [rdi+0x68]
    test rdx, rdx
    je Gear3Two
    cmp qword ptr [rdx+0xc0], 0
    je Gear3Two
    lea rax, [rdx+0xc0]
    jmp Gear3End

.section .equip4,"ax"
    jmp gear_read_4
.section .roster,"ax"
# LevelPlayerWeaponManager.StartSuper
gear_read_4:
    cmp ecx, 3
    ja Gear4Invalid
    test ecx, ecx
    je Gear4One
    cmp ecx, 1
    je Gear4Two
    mov rdx, [rdi+0x68]
    test rdx, rdx
    je Gear4Two
    cmp qword ptr [rdx+0xc0], 0
    je Gear4Two
    lea rax, [rdx+0xc0]
    jmp Gear4End

.section .equip5,"ax"
    jmp gear_read_5
.section .roster,"ax"
# LevelPlayerAnimationController.OnSuper
gear_read_5:
    cmp ecx, 3
    ja Gear5Invalid
    test ecx, ecx
    je Gear5One
    cmp ecx, 1
    je Gear5Two
    mov rdx, [rdi+0x68]
    test rdx, rdx
    je Gear5Two
    cmp qword ptr [rdx+0xc0], 0
    je Gear5Two
    lea rax, [rdx+0xc0]
    jmp Gear5End

# Session choices use two weapon indices per byte. The high four bits of
# the membership byte store two independent two-bit super indices.
# No selection is ever written into the game's saved loadouts.
.section .roster,"ax"
.global get_choice
get_choice:
    mov rdx, [rip+ManagerType]
    mov rdx, [rdx+0xa0]
    cmp edi, 2
    je .LsuperChoice
    lea rdx, [rdx+rsi+0x2c]
    lea ecx, [rdi*4]
    mov r8d, 15
    jmp .LreadChoice
.LsuperChoice:
    add rdx, 0x2d
    lea ecx, [rsi+rsi]
    mov r8d, 3
.LreadChoice:
    movzx eax, byte ptr [rdx]
    shr eax, cl
    and eax, r8d
    ret
.global set_choice
set_choice:
    push rdx
    call get_choice
    pop rax
    and eax, r8d
    shl r8d, cl
    shl eax, cl
    not r8d
    and [rdx], r8b
    or [rdx], al
    ret
# RDI = field, ESI = one-based choice. EAX = verified item ID or zero.
.global owned_item
owned_item:
    push rbx
    push r14
    push r15
    mov r14d, edi
    mov ebx, esi
    test ebx, ebx
    je .Lunowned
    cmp ebx, 9
    ja .Lunowned
    cmp edi, 2
    jne .LreadItem
    cmp ebx, 3
    ja .Lunowned
    add ebx, 9
.LreadItem:
    lea rax, [rip+item_table]
    mov r15d, [rax+rbx*4]
    xor edi, edi
    xor esi, esi
    call CurrentSlot
    cmp eax, 2
    ja .Lunowned
    xor edi, edi
    mov esi, eax
    xor edx, edx
    call ReadSlot
    test rax, rax
    je .Lunowned
    mov rdi, rax
    mov rax, [rax+0x60]
    test rax, rax
    je .Lunowned
    cmp qword ptr [rax+0x18], 0
    je .Lunowned
    cmp qword ptr [rax+0x20], 0
    je .Lunowned
    mov esi, 0x7ffffffe
    mov edx, r15d
    xor ecx, ecx
    cmp r14d, 2
    je .LcheckSuper
    call IsUnlocked
    jmp .LownedAnswer
.LcheckSuper:
    call SuperUnlocked
.LownedAnswer:
    test al, al
    je .Lunowned
    mov eax, r15d
    jmp .LitemReturn
.Lunowned:
    xor eax, eax
.LitemReturn:
    pop r15
    pop r14
    pop rbx
    ret
item_table:
    .long 0,0x56d49a09,0x56d49a11,0x570f520f,0x577102df,0x5767bf2d
    .long 0x57694d74,0x58a3110f,0x5d7a0177,0x603f6a54
    .long 0x56d53d31,0x591c13ba,0x577a1293
item_names:
    .ascii "DEFPEASPRCHSLOBCHGROUCVGTWSCRK"
# RDI = managed clone, ESI = actor ID. Never edit the source object.
.global apply_equipment
apply_equipment:
    push rbx
    push r14
    push r15
    mov rbx, rdi
    mov r14d, esi
    xor r15d, r15d
.LapplyField:
    mov edi, r15d
    mov esi, r14d
    call get_choice
    mov edi, r15d
    mov esi, eax
    call owned_item
    test eax, eax
    je .LapplyNext
    mov [rbx+r15*4+0x10], eax
.LapplyNext:
    inc r15d
    cmp r15d, 3
    jb .LapplyField
    mov eax, [rbx+0x10]
    cmp eax, [rbx+0x14]
    jne .LapplyDone
    mov dword ptr [rbx+0x14], 0x7fffffff
.LapplyDone:
    mov rax, rbx
    pop r15
    pop r14
    pop rbx
    ret

# Hold Next Page or Lock to preview and edit the next loadout.
gear_modifier:
    push rbx
    xor edi, edi
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LmodifierEnd
    mov rbx, rax
    mov rdi, rbx
    mov esi, 11
    xor edx, edx
    call MappedButton
    test al, al
    jne .LmodifierActive
    mov rdi, rbx
    mov esi, 6
    xor edx, edx
    call MappedButton
    test al, al
    jne .LmodifierActive
    xor eax, eax
    jmp .LmodifierEnd
.LmodifierActive:
    mov rax, rbx
.LmodifierEnd:
    pop rbx
    ret
.global gear_keys
gear_keys:
    push rbx
    push r14
    push r15
    mov r14d, esi
    call gear_modifier
    test rax, rax
    je .LgearExit
    mov rbx, rax
    xor r15d, r15d
.LgearKey:
    lea rdx, [rip+gear_keys_list]
    movzx esi, byte ptr [rdx+r15]
    mov rdi, rbx
    xor edx, edx
    call Pressed
    test al, al
    jne .LfieldSelected
    inc r15d
    cmp r15d, 4
    jb .LgearKey
    jmp .LgearExit
.LfieldSelected:
    cmp r15d, 3
    je .LresetAll
    mov edi, r15d
    mov esi, r14d
    call get_choice
    mov ebx, eax
.Lcandidate:
    inc ebx
    cmp ebx, 9
    ja .LdefaultItem
    mov edi, r15d
    mov esi, ebx
    call owned_item
    test eax, eax
    je .Lcandidate
    cmp r15d, 2
    je .LsaveItem
    mov edi, r15d
    xor edi, 1
    mov esi, r14d
    call get_choice
    cmp eax, ebx
    je .Lcandidate
    jmp .LsaveItem
.LdefaultItem:
    xor ebx, ebx
.LsaveItem:
    mov edi, r15d
    mov esi, r14d
    mov edx, ebx
    call set_choice
    jmp .LgearExit
.LresetAll:
    dec r15d
    mov edi, r15d
    mov esi, r14d
    xor edx, edx
    call set_choice
    test r15d, r15d
    jne .LresetAll
.LgearExit:
    pop r15
    pop r14
    pop rbx
    ret
gear_keys_list:
    .byte 18,20,16,19

.global gear_preview
gear_preview:
    push rbx
    push r14
    push r15
    sub rsp, 16
    mov r14d, esi
    call gear_modifier
    test rax, rax
    je .LpreviewEnd
    xor r15d, r15d
    lea rbx, [rip+item_names]
.LnamePart:
    mov edi, r15d
    mov esi, r14d
    call get_choice
    cmp eax, 9
    jbe .Llabel
    xor eax, eax
.Llabel:
    lea eax, [rax+rax*2]
    mov eax, [rbx+rax]
    mov [rsp+r15*4], eax
    mov byte ptr [rsp+r15*4+3], 32
    inc r15d
    cmp r15d, 2
    jb .LnamePart
    mov edi, 2
    mov esi, r14d
    call get_choice
    add al, 48
    mov byte ptr [rsp+8], 83
    mov byte ptr [rsp+9], al
    mov byte ptr [rsp+10], 0
    movq xmm0, [rsp]
    mov eax, [rsp+8]
    movq [rsp+4], xmm0
    mov [rsp+12], eax
    mov dword ptr [rsp], 0x20203050
    lea eax, [r14+49]
    mov [rsp+1], al
    mov rsi, rsp
    xor edi, edi
    xor edx, edx
    call TextFromBytes
.LpreviewEnd:
    add rsp, 16
    pop r15
    pop r14
    pop rbx
    ret


.section .shopkeys,"ax"
    jmp shop_dispatch
.section .roster,"ax"
shop_dispatch:
    mov rdi, r15
    call shop_options
    mov eax, [r15+0x108]
    jmp ShopContinue

# Borrow the description line of the first shop panel while an extra
# controller holds the preview key. The purchase path is unchanged.
.global shop_options
shop_options:
    cmp dword ptr [rdi+0x50], 0
    jne .LshopExit
    cmp dword ptr [rdi+0x108], 1
    jne .LshopExit
    cmp byte ptr [rdi+0x138], 0
    jne .LshopExit
    cmp qword ptr [rdi+0x90], 0
    je .LshopExit
    mov rax, [rdi+0x60]
    test rax, rax
    je .LshopExit
    mov edx, [rdi+0x10c]
    cmp edx, [rax+0x18]
    jae .LshopExit
    push rbx
    push r14
    push r15
    mov r15, rdi
    mov rax, [rip+ManagerType]
    test rax, rax
    je .LshopDone
    mov r14, [rax+0xa0]
    test r14, r14
    je .LshopDone
    cmp qword ptr [r14+0x38], 0
    je .LshopDone
    mov ebx, 2
.LshopSlot:
    mov esi, ebx
    call gear_modifier
    test rax, rax
    jne .LshopSelect
    inc ebx
    cmp ebx, 4
    jb .LshopSlot
    test byte ptr [r14+0x2d], 1
    je .LshopDone
    and byte ptr [r14+0x2d], -2
    mov rdi, r15
    xor esi, esi
    call ShopRestore
    jmp .LshopDone
.LshopSelect:
    mov esi, ebx
    call gear_keys
    mov esi, ebx
    call gear_preview
    test rax, rax
    je .LshopDone
    mov rsi, rax
    mov rdi, [r15+0x90]
    xor edx, edx
    call ShopText
    or byte ptr [r14+0x2d], 1
.LshopDone:
    pop r15
    pop r14
    pop rbx
.LshopExit:
    ret

.section .maptick,"ax"
    call map_dispatch
.section .roster,"ax"
map_dispatch:
    push rbx
    call MapCanMove
    mov rdi, [rbx+0x60]
    test rdi, rdi
    je .LmapReturn
    cmp dword ptr [rdi+0x68], 2
    jb .LnativeMapTick
    movzx esi, al
    call cache_map_point
    jmp .LmapReturn
.LnativeMapTick:
    test al, al
    je .LmapReturn
    mov rdi, [rbx+0x60]
    test rdi, rdi
    je .LmapAllow
    cmp dword ptr [rdi+0x68], 0
    jne .LmapAllow
    cmp dword ptr [rdi+0x64], 0
    jne .LmapAllow
    cmp byte ptr [rdi+0x6c], 0
    jne .LmapAllow
    call map_update
.LmapAllow:
    mov eax, 1
.LmapReturn:
    pop rbx
    ret

# The original camera has just read P1's world position. Its next
# branch consumes ZF: clear for the native pair, set for a final center.
.section .mapfocus,"ax"
    call map_camera_center
.section .coop,"ax"
.global map_camera_center
map_camera_center:
    movq xmm0, [rbp-0x38]
    test byte ptr [rbx+0x93], 12
    je .LcameraNative
    push r14
    sub rsp, 32
    movq [rsp], xmm0
    call map_host
    movq xmm0, [rsp]
    cmp rax, rbx
    jne .LcameraFallback
    movzx r14d, byte ptr [rbx+0x93]
    and r14b, [rbx+0x6e]
    and r14b, [rbx+0x6f]
    and r14d, 12
    je .LcameraFallback
    mov eax, [rdx+0x8c]
    mov [rsp+8], eax
    mov eax, [rbx+0x94]
    mov [rsp+12], eax
    movaps xmm1, xmm0
    test r12b, r12b
    je .LcameraExtras
    mov rax, [rdx+0x90]
    mov rdi, [rax+0x28]
    test rdi, rdi
    je .LcameraSingle
    cmp qword ptr [rdi+0x10], 0
    je .LcameraSingle
    call world_point
    test eax, eax
    je .LcameraSingle
    movaps xmm1, xmm0
    movq xmm0, [rsp]
    minps xmm0, xmm1
    movq xmm2, [rsp]
    maxps xmm1, xmm2
    jmp .LcameraExtras
.LcameraSingle:
    movq xmm0, [rsp]
    movaps xmm1, xmm0
.LcameraExtras:
    movq xmm2, [rsp+8]
    call decode_map_points
    test r14b, 4
    je .LcameraFourth
    minps xmm0, xmm2
    maxps xmm1, xmm2
.LcameraFourth:
    test r14b, 8
    je .LcameraMidpoint
    movhlps xmm2, xmm2
    minps xmm0, xmm2
    maxps xmm1, xmm2
.LcameraMidpoint:
    addps xmm0, xmm1
    mov eax, 0x3f000000
    movd xmm1, eax
    shufps xmm1, xmm1, 0
    mulps xmm0, xmm1
    movq xmm0, xmm0
    add rsp, 32
    pop r14
    xor eax, eax
    ret
.LcameraFallback:
    add rsp, 32
    pop r14
.LcameraNative:
    test r12b, r12b
    ret

# The five maps use small world coordinates. Retain seven fractional
# bits for smooth panning and precise distance checks without pointers.
decode_map_points:
    punpcklwd xmm2, xmm2
    psrad xmm2, 16
    cvtdq2ps xmm2, xmm2
    mov eax, 0x3c000000
    movd xmm3, eax
    shufps xmm3, xmm3, 0
    mulps xmm2, xmm3
    ret

.section .roster,"ax"
# Map doors and save data still use the two original slots.
# P1's two padding bytes hold scene-local presence and input setup flags.
.global map_update
map_update:
    push rbx
    push r14
    push r15
    mov r15, rdi
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LmapEnd
    xor edi, edi
    call IsPaused
    test al, al
    jne .LmapEnd
    xor edi, edi
    xor esi, esi
    call CurrentMap
    test rax, rax
    je .LmapEnd
    mov r14, [rax+0x90]
    test r14, r14
    je .LmapEnd
    cmp dword ptr [r14+0x18], 2
    jne .LmapEnd
    cmp [r14+0x20], r15
    jne .LmapEnd
    mov esi, 2
    mov rdi, r15
    mov rdx, [r14+0x28]
    call map_slot
    mov esi, 3
    mov rdi, r15
    mov rdx, [r14+0x28]
    call map_slot
.LmapEnd:
    pop r15
    pop r14
    pop rbx
    ret
map_slot:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov r15, rdi
    mov r12d, esi
    mov r13, rdx
    mov ecx, esi
    mov r14d, 1
    shl r14d, cl
    xor edi, edi
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LmapAbsent
    mov rbx, rax
    mov rdi, [rax+0x38]
    test rdi, rdi
    je .LmapAbsent
    xor esi, esi
    call JoystickCount
    test eax, eax
    jle .LmapAbsent
    test [r15+0x6f], r14b
    jne .LmapReady
    mov rdi, rbx
    call enable_join_input
    test al, al
    je .LmapSlotEnd
    or [r15+0x6f], r14b
.LmapReady:
    test [r15+0x6e], r14b
    jne .LmapActive
    mov rax, [rip+ManagerType]
    mov rax, [rax+0xa0]
    test [rax+0x2d], r14b
    jne .LmapCreate
    mov rdi, rbx
    mov esi, 2
    xor edx, edx
    call Pressed
    test al, al
    je .LmapSlotEnd
.LmapCreate:
    mov rdi, r15
    mov esi, r12d
    mov rdx, r13
    call map_add
    test rax, rax
    je .LmapSlotEnd
    or [r15+0x6e], r14b
    mov rax, [rip+ManagerType]
    mov rax, [rax+0xa0]
    or [rax+0x2d], r14b
    jmp .LmapSlotEnd
.LmapAbsent:
    not r14b
    and [r15+0x6f], r14b
    jmp .LmapSlotEnd
.LmapActive:
.LmapSlotEnd:
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret

.global map_add
map_add:
    push rbx
    push r12
    push r13
    push r14
    push r15
    sub rsp, 32
    mov r15, rdi
    mov r12d, esi
    mov r13, rdx
    mov rax, [rip+ManagerType]
    mov rax, [rax+0xa0]
    mov r14, [rax+0x30]
    test r14, r14
    je .LmapFail
    cmp [r14+0x18], r12d
    jbe .LmapFail
    mov rdi, [rip+MapInitType]
    test rdi, rdi
    je .LmapFail
    call NewMapInit
    test rax, rax
    je .LmapFail
    mov rbx, rax
    mov rdi, r15
    xor esi, esi
    call GetTransform
    test rax, rax
    je .LmapFail
    mov rdi, rax
    xor esi, esi
    call GetPosition
    movq [rbx+0x10], xmm0
    mov dword ptr [rbx+0x18], 0
    mov qword ptr [rsp], 0
    test r13, r13
    je .LmapBuild
    cmp qword ptr [r13+0x10], 0
    je .LmapBuild
    mov rdi, r13
    xor esi, esi
    call ReadName
    test rax, rax
    je .LmapFail
    mov [rsp], rax
    mov rdi, r15
    xor esi, esi
    call ReadName
    test rax, rax
    je .LmapFail
    mov rdi, r13
    mov rsi, rax
    xor edx, edx
    call WriteName
.LmapBuild:
    # Skip the two-element cookie return animation for an extra actor.
    mov al, [r14+r12+0x20]
    mov [rsp+8], al
    mov byte ptr [r14+r12+0x20], 0
    xor edi, edi
    mov esi, r12d
    mov rdx, rbx
    xor ecx, ecx
    call CreateMapPlayer
    mov rbx, rax
    mov al, [rsp+8]
    mov [r14+r12+0x20], al
    mov rsi, [rsp]
    test rsi, rsi
    je .LmapBack
    mov rdi, r13
    xor edx, edx
    call WriteName
    jmp .LmapBack
.LmapFail:
    xor ebx, ebx
.LmapBack:
    mov rax, rbx
    add rsp, 32
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret

# Run after the native animator, then restore the original ladder path.
.section .mapdraw,"ax"
    jmp map_late_update
.section .menu,"ax"
.global map_late_update
map_late_update:
    mov rax, [rdi+0x60]
    test rax, rax
    je MapLateContinue
    mov ecx, [rax+0x68]
    sub ecx, 2
    cmp ecx, 1
    ja .LmapMotor
    push rdi
    mov rdi, rax
    call draw_map_partner
    pop rdi
    mov rax, [rdi+0x60]
.LmapMotor:
    test rax, rax
    jmp MapLateContinue

# Keep all references on the instantiated prefab. The first two array
# entries are the original portal ghosts. Indices 2 and 3 select the
# normal and gold renderers. The two loading poses are at 30 and 31.
.global draw_map_partner
draw_map_partner:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov r12d, [rdi+0x68]
    mov r14, [rdi+0x80]
    test r14, r14
    je .LmapDrawEnd
    mov r13, [r14+0xc0]
    test r13, r13
    je .LmapDrawEnd
    cmp qword ptr [r13+0x10], 0
    je .LmapDrawEnd
    mov r15, [r14+0xa0]
    test r15, r15
    je .LmapDrawEnd
    cmp dword ptr [r15+0x18], 32
    jne .LmapDrawEnd
    mov rbx, [r15+r12*8+0x20]
    mov r12, [r15+r12*8+0x100]
    test rbx, rbx
    je .LmapDrawEnd
    test r12, r12
    je .LmapDrawEnd
    cmp qword ptr [rbx+0x10], 0
    je .LmapDrawEnd
    cmp qword ptr [r12+0x10], 0
    je .LmapDrawEnd
    xor edi, edi
    call GameTime
    mov eax, 0x41c00000
    movd xmm1, eax
    mulss xmm0, xmm1
    cvttss2si eax, xmm0
    cmp dword ptr [r14+0xbc], 1
    je .LmapRun
    shr eax, 1
    xor edx, edx
    mov ecx, 10
    div ecx
    mov eax, edx
    jmp .LmapPose
.LmapRun:
    and eax, 15
    add eax, 10
.LmapPose:
    mov rdi, [r15+rax*8+0x40]
    test rdi, rdi
    je .LmapLoading
    cmp qword ptr [rdi+0x10], 0
    je .LmapLoading
    xor esi, esi
    call ReadSprite
    test rax, rax
    je .LmapLoading
    mov r15, rax
    mov rdi, rax
    xor esi, esi
    call SpriteTexture
    test rax, rax
    je .LmapLoading
    cmp qword ptr [rax+0x10], 0
    je .LmapLoading
    mov rdi, rbx
    mov rsi, r15
    xor edx, edx
    call WriteSprite
    jmp .LmapDisplay
.LmapLoading:
    # Keep a native map pose visible until the level atlas is ready.
    xchg rbx, r12
    mov rdi, rbx
    xor esi, esi
    call ReadSprite
    test rax, rax
    je .LmapDrawEnd
    mov rdi, rax
    xor esi, esi
    call SpriteTexture
    test rax, rax
    je .LmapDrawEnd
    cmp qword ptr [rax+0x10], 0
    je .LmapDrawEnd
.LmapDisplay:
    # Read the native horizontal direction. Preserve facing when idle.
    mov eax, [r14+0xd0]
    test eax, eax
    je .LmapLayer
    shr eax, 31
    mov esi, eax
    mov rdi, rbx
    xor edx, edx
    call SetMirror
.LmapLayer:
    mov rdi, r13
    xor esi, esi
    call ReadLayer
    mov rdi, rbx
    mov esi, eax
    xor edx, edx
    call WriteLayer
    mov rdi, r13
    xor esi, esi
    call ReadOrder
    mov rdi, rbx
    mov esi, eax
    xor edx, edx
    call WriteOrder
    mov rdi, rbx
    mov esi, 1
    xor edx, edx
    call SetVisible
    mov rdi, r12
    xor esi, esi
    xor edx, edx
    call SetVisible
    mov rdi, r13
    xor esi, esi
    xor edx, edx
    call SetVisible
.LmapDrawEnd:
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret

.section .firstactor,"ax"
    jmp pick_first
.section .randomactor,"ax"
    jmp pick_random
.section .upper,"ax"
    jmp track_highest
.section .allowcenter,"ax"
    nop
.section .allowfocus,"ax"
    nop

.section .coop,"ax"
# Preserve original selection in ordinary one- and two-player scenes.
.global party_array
party_array:
    mov rax, [rip+LevelType]
    test rax, rax
    je .LnoParty
    mov rax, [rax+0xa0]
    test rax, rax
    je .LnoParty
    mov rax, [rax]
    test rax, rax
    je .LnoParty
    cmp qword ptr [rax+0x10], 0
    je .LnoParty
    cmp byte ptr [rax+0xd0], 0
    je .LnoParty
    mov rax, [rax+0xb0]
    test rax, rax
    je .LnoParty
    cmp dword ptr [rax+0x18], 4
    jne .LnoParty
    mov rdx, [rax+0x30]
    or rdx, [rax+0x38]
    je .LnoParty
    ret
.LnoParty:
    xor eax, eax
    ret
pick_first:
    call party_array
    test rax, rax
    je .LnativeFirst
    mov rdi, rax
    call living_anchor
    test rax, rax
    je .LnativeFirst
    pop rbp
    ret
.LnativeFirst:
    xor edi, edi
    xor esi, esi
    xor edx, edx
    call PlayerAlive
    jmp FirstContinue
pick_random:
    call party_array
    test rax, rax
    je .LnativeRandom
    mov rdi, rax
    call random_survivor
    test rax, rax
    je .LnativeRandom
    add rsp, 8
    pop rbx
    pop rbp
    ret
.LnativeRandom:
    mov rdi, [rip+ManagerType]
    mov rax, [rdi+0xa0]
    jmp RandomContinue
track_highest:
    call party_array
    test rax, rax
    je .LnativeTop
    mov rdi, rax
    call upper_position
    test eax, eax
    jne TopReturn
.LnativeTop:
    mov rdi, [rip+ManagerType]
    mov rax, [rdi+0xa0]
    jmp TopContinue

# Compact the live references on the stack for this one query.
.global random_survivor
random_survivor:
    push rbx
    push r14
    push r15
    sub rsp, 32
    mov rbx, rdi
    xor r14d, r14d
    xor r15d, r15d
.LrollNext:
    mov rdi, [rbx+r14*8+0x20]
    inc r14d
    test rdi, rdi
    je .LrollSkip
    cmp qword ptr [rdi+0x10], 0
    je .LrollSkip
    mov [rsp+r15*8], rdi
    xor esi, esi
    call IsDead
    test al, al
    jne .LrollSkip
    inc r15d
.LrollSkip:
    cmp r14d, 4
    jne .LrollNext
    xor eax, eax
    test r15d, r15d
    je .LrollEnd
    cmp r15d, 1
    je .LrollPick
    xor edi, edi
    xor esi, esi
    mov edx, r15d
    xor ecx, ecx
    call RandomInt
    cmp eax, r15d
    jb .LrollPick
    xor eax, eax
.LrollPick:
    mov rax, [rsp+rax*8]
.LrollEnd:
    add rsp, 32
    pop r15
    pop r14
    pop rbx
    ret

# Mean horizontal position and highest vertical position of live actors.
.global upper_position
upper_position:
    push rbx
    push r14
    push r15
    sub rsp, 16
    mov rbx, rdi
    xor r14d, r14d
    xor r15d, r15d
    mov dword ptr [rsp], 0
    mov dword ptr [rsp+4], 0xff800000
.LupperNext:
    mov rdi, [rbx+r14*8+0x20]
    inc r14d
    test rdi, rdi
    je .LupperSkip
    cmp qword ptr [rdi+0x10], 0
    je .LupperSkip
    mov [rsp+8], rdi
    xor esi, esi
    call IsDead
    test al, al
    jne .LupperSkip
    mov rdi, [rsp+8]
    xor esi, esi
    call GetTransform
    test rax, rax
    je .LupperSkip
    mov rdi, rax
    xor esi, esi
    call GetPosition
    addss xmm0, [rsp]
    movss [rsp], xmm0
    shufps xmm0, xmm0, 0x55
    maxss xmm0, [rsp+4]
    movss [rsp+4], xmm0
    inc r15d
.LupperSkip:
    cmp r14d, 4
    jne .LupperNext
    mov eax, r15d
    test eax, eax
    je .LupperEnd
    cvtsi2ss xmm1, eax
    movq xmm0, [rsp]
    divss xmm0, xmm1
.LupperEnd:
    add rsp, 16
    pop r15
    pop r14
    pop rbx
    ret

.section .padowner,"ax"
    jmp preserve_owner
.section .slotreset,"ax"
    jmp slot_reset
.section .titlereset,"ax"
    jmp title_reset

.section .roster,"ax"
# CheckForControllerPress and CheckForUnconnectedControllerPress meet
# here before PlayerManager.Update takes ownership of a controller.
preserve_owner:
    test r13, r13
    je .Lprimary
    mov rdi, rax
    call second_candidate
.Lprimary:
    mov rdi, [rip+ManagerType]
    jmp OwnerContinue

.global second_candidate
second_candidate:
    test rdi, rdi
    je .LnoCandidate
    push rbx
    push r14
    push r15
    mov rbx, rdi
    mov r14d, 2
.LownerLoop:
    xor edi, edi
    mov esi, r14d
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LownerNext
    mov rdi, [rax+0x38]
    test rdi, rdi
    je .LownerNext
    mov rsi, rbx
    xor edx, edx
    call OwnsController
    test al, al
    jne .Lreserved
.LownerNext:
    inc r14d
    cmp r14d, 4
    jb .LownerLoop
    mov rax, rbx
    jmp .LcandidateEnd
.Lreserved:
    xor eax, eax
.LcandidateEnd:
    pop r15
    pop r14
    pop rbx
    ret
.LnoCandidate:
    xor eax, eax
    ret

# Only a session exit clears opt-ins and temporary equipment together.
# Keep the character preference at +0x2c and the managed array at +0x30.
.global clear_session
clear_session:
    mov rax, [rip+ManagerType]
    test rax, rax
    je .Lcleared
    mov rax, [rax+0xa0]
    test rax, rax
    je .Lcleared
    mov byte ptr [rax+0x2d], 0
    mov word ptr [rax+0x2e], 0
.Lcleared:
    ret
slot_reset:
    push rbp
    mov rbp, rsp
    call clear_session
    push r15
    jmp SlotContinue
title_reset:
    push rbp
    mov rbp, rsp
    call clear_session
    push rbx
    push rax
    jmp TitleContinue


.section .menu,"ax"
# Each character uses a private material. Aim and jump shots hide the main
# renderer. Set the same palette on their layers during sprite activation.
dress_chalice:
    mov rsi, [r14+0x70]
    test rsi, rsi
    je .LpaletteEnd
    mov eax, [rsi+0x80]
    sub eax, 2
    cmp eax, 1
    ja .LpaletteEnd
    push rbx
    push r12
    push r15
    mov rbx, [r14+0xa8]
    call palette_array
    mov rbx, [r14+0x120]
    call palette_array
    pop r15
    pop r12
    pop rbx
    mov rdi, [r14+0x168]
    mov rsi, [r14+0x70]
    jmp refresh_chalice
.LpaletteEnd:
    ret
# Private helper called only from dress_chalice. RBX holds the array.
palette_array:
    test rbx, rbx
    je .LpaletteEnd
    mov r15, [rbx+0x18]
    cmp r15, 32
    ja .LpaletteEnd
    push rax
    xor r12d, r12d
.LlayerLoop:
    cmp r12d, r15d
    jae .LlayersDone
    mov rdi, [rbx+r12*8+0x20]
    mov rsi, [r14+0x70]
    call refresh_chalice
    inc r12d
    jmp .LlayerLoop
.LlayersDone:
    pop rax
    ret

# Show a confirmation in the selected player's name field. A missing
# profile must never allow a blind confirmation.
profile_prompt:
    mov rcx, [rip+LevelType]
    mov rcx, [rcx+0xa0]
    mov rcx, [rcx]
    cmp [rcx+0xd2], sil
    jne gear_preview
    push rcx
    cmp esi, 2
    lea rsi, [rip+remove_three]
    lea rax, [rip+remove_four]
    cmovne rsi, rax
    xor edi, edi
    xor edx, edx
    call TextFromBytes
    pop rcx
    test rax, rax
    je .LnotReady
    mov byte ptr [rcx+0xd5], 1
.LnotReady:
    ret
remove_three: .asciz "Remove P3? X/O"
remove_four: .asciz "Remove P4? X/O"

# Only P1 may select a removal. Require a separate confirm edge after
# the prompt is ready, with no equipment, lock or page modifier held.
handle_menu:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov r13, rdi
    mov r15, rsi
    xor edi, edi
    xor esi, esi
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LclearMenu
    mov rbx, rax
    movzx r14d, byte ptr [r15+0xd2]
    test r14d, r14d
    je .LcheckModifiers
    mov esi, 14
    call host_press
    test al, al
    jne .LcancelRemoval
    mov esi, 8
    call host_press
    test al, al
    jne .LcancelRemoval
    mov esi, 15
    call host_press
    test al, al
    jne .LcancelRemoval
.LcheckModifiers:
    xor r12d, r12d
.LmodifierLoop:
    lea rax, [rip+menu_modifiers]
    movzx esi, byte ptr [rax+r12]
    mov rdi, rbx
    xor edx, edx
    call MappedButton
    test al, al
    jne .LskipRemoval
    inc r12d
    cmp r12d, 4
    jb .LmodifierLoop
    test r14d, r14d
    je .LopenPrompt
    cmp byte ptr [r15+0xd5], 1
    jne .LmenuUsed
    mov esi, 13
    call host_press
    test al, al
    je .LmenuUsed
    mov rdi, r15
    mov esi, r14d
    call leave_slot
    lea rcx, [r14+r14*2]
    mov byte ptr [r15+rcx+0xcd], 30
.LcancelRemoval:
    mov byte ptr [r15+0xd2], 0
    mov byte ptr [r15+0xd5], 0
    jmp .LmenuUsed
.LopenPrompt:
    mov esi, 18
    call host_press
    movzx r12d, al
    mov esi, 20
    call host_press
    cmp al, r12b
    je .LmenuMove
    mov r14d, 3
    sub r14d, r12d
    mov esi, r14d
    call find_extra
    test rax, rax
    je .LmenuMove
    mov rdi, rax
    xor esi, esi
    call IsDead
    test al, al
    jne .LmenuMove
    mov [r15+0xd2], r14b
    mov byte ptr [r15+0xd5], 0
    jmp .LmenuUsed
.LskipRemoval:
    test r14d, r14d
    jne .LcancelRemoval
.LmenuMove:
    mov r14d, 2
.LmenuNext:
    mov esi, r14d
    call gear_modifier
    test rax, rax
    jne .LmenuSkip
    mov ebx, 16
    mov esi, r14d
    call try_pause
    test al, al
    jne .LmenuUp
    mov ebx, 19
    mov esi, r14d
    call try_pause
    test al, al
    jne .LmenuDown
.LmenuSkip:
    inc r14d
    cmp r14d, 4
    jb .LmenuNext
.LclearMenu:
    xor eax, eax
    jmp .LmenuEnd
.LmenuUp:
    mov esi, -1
    jmp .LmenuChoose
.LmenuDown:
    mov esi, 1
.LmenuChoose:
    add esi, [r13+0x98]
    mov rdi, r13
    xor edx, edx
    call SetSelection
.LmenuUsed:
    mov eax, 1
.LmenuEnd:
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret
host_press:
    mov rdi, rbx
    xor edx, edx
    jmp Pressed
menu_modifiers: .byte 5,6,11,12

# Leave all other screens on the native accept and cancel handlers.
.section .acceptone,"ax"
    call menu_button
.section .accepttwo,"ax"
    call menu_button
.section .cancelkey,"ax"
    call menu_button
.section .menu,"ax"
menu_button:
    push rbx
    mov ebx, esi
    call OriginalKey
    test al, al
    jne .LmenuButtonEnd
    mov esi, 2
    call try_pause
    test al, al
    jne .LmenuButtonEnd
    mov esi, 3
    call try_pause
    test al, al
    jne .LmenuButtonEnd
    mov esi, ebx
    xor edx, edx
    pop rbx
    jmp map_panel_button
.LmenuButtonEnd:
    pop rbx
    ret



# Let the normal parry run first. Track a pending contact in one byte
# of the ghost's padding between exiting (0x98) and playerInput (0xa0).
# Zero means no rescuer. The target ID is separate and can be zero (P1).
.section .ghostcheck,"ax"
    call check_ghost
    test al, al
.section .roster,"ax"
check_ghost:
    movzx eax, byte ptr [rbx+0x98]
    test al, al
    jne .LghostReturn
    cmp dword ptr [rbx+0xac], 0
    jne .LghostReturn
    cmp dword ptr [rbx+0xa8], 10
    jae .LghostReturn
    cmp qword ptr [rbx+0xb0], 0
    je .LghostReturn
    cmp qword ptr [rbx+0xb8], 0
    je .LghostReturn
    push r12
    push r13
    push r14
    push r15
    sub rsp, 24
    mov r15, [rbx+0x68]
    test r15, r15
    je .LghostEnd
    cmp qword ptr [r15+0x10], 0
    je .LghostEnd
    call party_array
    test rax, rax
    je .LghostEnd
    mov r12, rax
    mov rax, [rip+LevelType]
    mov rax, [rax+0xa0]
    mov rax, [rax]
    cmp dword ptr [rax+0x6c], 0
    jne .LghostEnd
    cmp byte ptr [rax+0xf0], 0
    jne .LghostEnd
    mov ecx, [rbx+0x88]
    cmp ecx, 3
    ja .LghostEnd
    mov rdi, [r12+rcx*8+0x20]
    test rdi, rdi
    je .LghostEnd
    cmp qword ptr [rdi+0x10], 0
    je .LghostEnd
    cmp [rdi+0x80], ecx
    jne .LghostEnd
    xor esi, esi
    call IsDead
    test al, al
    je .LghostEnd
    xor edi, edi
    call IsPaused
    test al, al
    jne .LghostEnd
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LghostEnd
    movzx eax, byte ptr [rbx+0x99]
    mov byte ptr [rbx+0x99], 0
    mov [rsp+8], eax
    mov r13d, 2
.LrescueCandidate:
    mov r14, [r12+r13*8+0x20]
    test r14, r14
    je .LnextCandidate
    cmp qword ptr [r14+0x10], 0
    je .LnextCandidate
    cmp [r14+0x80], r13d
    jne .LnextCandidate
    cmp byte ptr [r14+0x88], 0
    jne .LnextCandidate
    cmp [rbx+0x88], r13d
    je .LnextCandidate
    mov rdi, r14
    xor esi, esi
    call IsDead
    test al, al
    jne .LnextCandidate
    cmp [rsp+8], r13d
    je .LfinishContact
    cmp dword ptr [rsp+8], 0
    jne .LnextCandidate
    cmp byte ptr [r15+0x88], 0
    je .LghostEnd
    # LevelPlayerMotor.Parrying must be active during a real dash.
    mov rax, [r14+0xc0]
    test rax, rax
    je .LnextCandidate
    cmp qword ptr [rax+0x10], 0
    je .LnextCandidate
    cmp byte ptr [rax+0x92], 0
    je .LnextCandidate
    mov rax, [rax+0xc0]
    test rax, rax
    je .LnextCandidate
    mov eax, [rax+0x10]
    dec eax
    cmp eax, 2
    ja .LnextCandidate
    mov rdi, r15
    call world_point
    test eax, eax
    je .LghostEnd
    movq [rsp], xmm0
    mov rdi, r14
    call world_point
    test eax, eax
    je .LnextCandidate
    movq xmm1, [rsp]
    subps xmm0, xmm1
    mulps xmm0, xmm0
    movaps xmm1, xmm0
    shufps xmm1, xmm1, 0x55
    addss xmm0, xmm1
    movss xmm1, [rip+contact_squared]
    ucomiss xmm1, xmm0
    jb .LnextCandidate
    # Give native collision processing a frame to credit the card and
    # consume the ghost. Never grant meter, health or score here.
    mov [rbx+0x99], r13b
    jmp .LghostEnd
.LnextCandidate:
    inc r13d
    cmp r13d, 4
    jb .LrescueCandidate
    jmp .LghostEnd
.LfinishContact:
    # Awake registers OnParrySwitch on the switch's OnActivate delegate.
    # ActivateFromOtherSource plays its spark and then dispatches that event.
    cmp qword ptr [r15+0x68], 0
    je .LmissingListener
    mov rdi, r15
    xor esi, esi
    call ActivateHeart
    jmp .LghostEnd
.LmissingListener:
    mov rdi, rbx
    xor esi, esi
    xor edx, edx
    call GhostContact
.LghostEnd:
    movzx eax, byte ptr [rbx+0x98]
    add rsp, 24
    pop r15
    pop r14
    pop r13
    pop r12
.LghostReturn:
    ret
contact_squared: .float 2916.0

# Read a live component's world coordinates for this frame only.
world_point:
    push rbx
    xor esi, esi
    call GetTransform
    test rax, rax
    je .LnoPoint
    mov rdi, rax
    xor esi, esi
    call GetPosition
    mov eax, 1
    pop rbx
    ret
.LnoPoint:
    xor eax, eax
    pop rbx
    ret


.section .checknear,"ax"
    call map_near
.section .firstnear,"ax"
    call map_near
.section .againnear,"ax"
    call map_near
.section .anynear,"ax"
    call map_near
.section .hostnear,"ax"
    call map_near
.section .anypress,"ax"
    call map_press
.section .hostpress,"ax"
    call map_press
.section .roster,"ax"
# Never add a third index to the native two-entry prompt, door or save
# arrays. Cache only signed numeric positions in alignment padding after
# Map.CurrentState and P1.hideInteractionPrompts. No managed pointers.
cache_map_point:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov r15d, esi
    mov r14, rdi
    mov r13d, [rdi+0x68]
    cmp r13d, 3
    ja .LcacheEnd
    cmp r13d, 2
    jb .LcacheEnd
    call map_host
    test rax, rax
    je .LcacheEnd
    mov rbx, rax
    mov r12, rdx
    mov ecx, r13d
    mov eax, 1
    shl eax, cl
    mov r13d, eax
    not al
    and [rbx+0x91], al
    and [rbx+0x93], al
    test [rbx+0x6e], r13b
    je .LcacheEnd
    test [rbx+0x6f], r13b
    je .LcacheEnd
    # A held join key, a ladder or a hidden prompt does not remove a
    # player from the camera. Only the interaction mask depends on them.
    mov rdi, r14
    call world_point
    test eax, eax
    je .LcacheEnd
    mov eax, 0x43000000
    movd xmm1, eax
    shufps xmm1, xmm1, 0
    mulps xmm0, xmm1
    cvtps2dq xmm0, xmm0
    packssdw xmm0, xmm0
    movd eax, xmm0
    cmp r13d, 4
    jne .LcacheLast
    mov [r12+0x8c], eax
    jmp .LcacheValid
.LcacheLast:
    mov [rbx+0x94], eax
.LcacheValid:
    or [rbx+0x93], r13b
    test r15d, r15d
    je .LcacheEnd
    cmp dword ptr [r14+0x64], 0
    jne .LcacheEnd
    cmp byte ptr [r14+0x6c], 0
    jne .LcacheEnd
    cmp byte ptr [r14+0x90], 0
    jne .LcacheEnd
    # Release the join key before this controller can activate a door.
    test [rbx+0x92], r13b
    jne .LcachePosition
    xor edi, edi
    mov esi, [r14+0x68]
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LcacheEnd
    mov rdi, rax
    mov esi, 2
    xor edx, edx
    call MappedButton
    test al, al
    jne .LcacheEnd
    or [rbx+0x92], r13b
.LcachePosition:
    or [rbx+0x91], r13b
.LcacheEnd:
    mov eax, r15d
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret

map_host:
    push rbx
    xor edi, edi
    xor esi, esi
    call CurrentMap
    pop rbx
    test rax, rax
    je .LnoMapHost
    mov rdx, rax
    cmp dword ptr [rdx+0x88], 1
    jne .LnoMapHost
    mov rax, [rdx+0x90]
    test rax, rax
    je .LnoMapHost
    cmp dword ptr [rax+0x18], 2
    jne .LnoMapHost
    mov rax, [rax+0x20]
    test rax, rax
    je .LnoMapHost
    cmp qword ptr [rax+0x10], 0
    je .LnoMapHost
    cmp dword ptr [rax+0x68], 0
    jne .LnoMapHost
    ret
.LnoMapHost:
    xor eax, eax
    ret

.section .menu,"ax"
# Preserve the P2-only and simultaneous P1+P2 rules. A regular interaction
# may use the first dialogue entry for a nearby extra player.
map_near:
    test esi, esi
    jne NativeNear
    push rbx
    mov rbx, rdi
    call NativeNear
    test al, al
    jne .LnearEnd
    mov rdi, rbx
    call near_partners
    test eax, eax
    setne al
.LnearEnd:
    pop rbx
    ret

# RBX is the entity in AbstractMapInteractiveEntity.Update. If the shared
# prompt is visible because of another player, check the actual initiator.
map_press:
    push r12
    call Pressed
    test al, al
    je .LtryPartner
    mov rdi, rbx
    xor esi, esi
    xor edx, edx
    call NativeNear
    test al, al
    jne .LpressEnd
.LtryPartner:
    mov rdi, rbx
    call near_partners
    mov r12d, eax
    test r12b, 4
    je .LtryFourth
    mov esi, 2
    call partner_confirm
    test al, al
    jne .LpressEnd
.LtryFourth:
    xor eax, eax
    test r12b, 8
    je .LpressEnd
    mov esi, 3
    call partner_confirm
.LpressEnd:
    pop r12
    ret
partner_confirm:
    push rbx
    xor edi, edi
    xor edx, edx
    call GetPlayerInput
    pop rbx
    test rax, rax
    je .LnoPartner
    mov rdi, rax
    mov esi, 13
    xor edx, edx
    jmp Pressed
.LnoPartner:
    xor eax, eax
    ret

# Match PlayerWithinDistance: use world position plus interactionPoint
# and the radius configured on the entity. Read both positions once.
near_partners:
    cmp dword ptr [rdi+0x70], 0
    je .LordinaryDoor
    cmp dword ptr [rdi+0x70], 2
    jne .LnoPartner
.LordinaryDoor:
    push rbx
    push r14
    push r15
    mov rbx, rdi
    call map_host
    test rax, rax
    je .LnoneNear
    movzx r14d, byte ptr [rax+0x91]
    and r14b, [rax+0x6e]
    and r14b, [rax+0x6f]
    and r14b, 12
    je .LnoneNear
    mov r15d, [rax+0x94]
    shl r15, 32
    mov eax, [rdx+0x8c]
    or r15, rax
    mov rdi, rbx
    call world_point
    test eax, eax
    je .LnoneNear
    movq xmm1, [rbx+0x74]
    addps xmm0, xmm1
    movlhps xmm0, xmm0
    movq xmm2, r15
    call decode_map_points
    movaps xmm1, xmm2
    subps xmm1, xmm0
    mulps xmm1, xmm1
    movaps xmm2, xmm1
    shufps xmm2, xmm2, 0xb1
    addps xmm1, xmm2
    movss xmm0, [rbx+0x7c]
    xorps xmm2, xmm2
    ucomiss xmm0, xmm2
    jbe .LnoneNear
    mulss xmm0, xmm0
    shufps xmm0, xmm0, 0
    cmpleps xmm1, xmm0
    movmskps eax, xmm1
    mov edx, eax
    and eax, 1
    and edx, 4
    shl eax, 2
    add edx, edx
    or eax, edx
    and eax, r14d
    jmp .LnearBack
.LnoneNear:
    xor eax, eax
.LnearBack:
    pop r15
    pop r14
    pop rbx
    ret


.section .popup_press0,"ax"
    call popup_press
.section .popup_press1,"ax"
    call popup_press
.section .popup_press2,"ax"
    call popup_press
.section .popup_press3,"ax"
    call popup_press
.section .popup_press4,"ax"
    call popup_press
.section .popup_press5,"ax"
    call popup_press
.section .popup_press6,"ax"
    call popup_press
.section .popup_press7,"ax"
    call popup_press
.section .popup_press8,"ax"
    call popup_press
.section .popup_press9,"ax"
    call popup_press
.section .popup_press10,"ax"
    call popup_press
.section .popup_press11,"ax"
    call popup_press
.section .popup_press12,"ax"
    call popup_press
.section .dialogue_press0,"ax"
    call dialogue_press
.section .dialogue_press1,"ax"
    call dialogue_press
.section .dialogue_press2,"ax"
    call dialogue_press
.section .dialogue_press3,"ax"
    call dialogue_press
.section .dialogue_press4,"ax"
    call dialogue_press
.section .dialogue_press5,"ax"
    call dialogue_press
.section .dialogue_press6,"ax"
    call dialogue_press
.section .dialogue_release0,"ax"
    call dialogue_release

# The heap display is disabled. Keep all modal input local to known
# dialogue and mission sites. No change to the global controller count.
.section .modal,"ax"
    ret
    .balign 16,0x90
popup_press:
    push rbx
    mov ebx, esi
    call Pressed
    jmp .LmodalFallback
dialogue_press:
    push rbx
    mov ebx, esi
    call UsualButton
.LmodalFallback:
    test al, al
    jne .LmodalReturn
    mov esi, ebx
    xor edx, edx
    call map_panel_button
.LmodalReturn:
    pop rbx
    ret
dialogue_release:
    push rbx
    mov ebx, esi
    call Released
    test al, al
    jne .LmodalReturn
    mov esi, ebx
    mov edx, 1
    call map_panel_button
    pop rbx
    ret

# Movement is locked during dialogue. Use actual membership and controller
# setup flags, independent of map state or distance to the original door.
map_members:
    push rbx
    xor edi, edi
    xor esi, esi
    call CurrentMap
    pop rbx
    test rax, rax
    je .LnoMapMember
    cmp qword ptr [rax+0x10], 0
    je .LnoMapMember
    mov rax, [rax+0x90]
    test rax, rax
    je .LnoMapMember
    cmp dword ptr [rax+0x18], 2
    jne .LnoMapMember
    mov rax, [rax+0x20]
    test rax, rax
    je .LnoMapMember
    cmp qword ptr [rax+0x10], 0
    je .LnoMapMember
    cmp dword ptr [rax+0x68], 0
    jne .LnoMapMember
    movzx ecx, byte ptr [rax+0x6e]
    and cl, [rax+0x6f]
    and cl, [rax+0x92]
    and ecx, 12
    mov eax, ecx
    ret
.LnoMapMember:
    xor eax, eax
    ret
map_panel_button:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov ebx, esi
    mov r12d, edx
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LpanelNone
    call map_members
    test eax, eax
    je .LpanelNone
    mov r13d, eax
    mov r14d, 2
.LpanelLoop:
    bt r13d, r14d
    jnc .LpanelNext
    xor edi, edi
    mov esi, r14d
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LpanelNext
    mov rdi, rax
    mov esi, ebx
    xor edx, edx
    test r12d, r12d
    jne .LpanelRelease
    call Pressed
    jmp .LpanelCheck
.LpanelRelease:
    call Released
.LpanelCheck:
    test al, al
    jne .LpanelBack
.LpanelNext:
    inc r14d
    cmp r14d, 4
    jb .LpanelLoop
.LpanelNone:
    xor eax, eax
.LpanelBack:
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret



# Show still allocates and fills one of the two original prompt slots.
# Retarget only the transform after the original glyph was initialized.
.section .prompttarget,"ax"
    call spawn_prompt
    pop rbx
    pop r14
    pop rbp
    ret
.section .modal,"ax"
spawn_prompt:
    push r12
    push r13
    push r15
    xor edi, edi
    mov rsi, [rbx+0x80]
    mov rdx, r14
    xor ecx, ecx
    movq xmm0, [rbx+0x88]
    call CreateDialogue
    mov r15, rax
    test rax, rax
    je .LpromptBack
    test r14, r14
    je .LpromptBack
    cmp dword ptr [r14+0x58], 0
    jne .LpromptBack
    mov rdi, rbx
    call near_partners
    test eax, eax
    je .LpromptBack
    mov r13d, eax
    mov rdi, rbx
    xor esi, esi
    xor edx, edx
    call NativeNear
    test al, al
    jne .LpromptBack
    mov rsi, [rip+MapSearch]
    test rsi, rsi
    je .LpromptBack
    xor edi, edi
    call FindMapControllers
    test rax, rax
    je .LpromptBack
    mov r12, rax
    mov ecx, [rax+0x18]
    cmp ecx, 16
    ja .LpromptBack
    bsf r13d, r13d
.LpromptScan:
    dec ecx
    js .LpromptBack
    mov rdi, [r12+rcx*8+0x20]
    test rdi, rdi
    je .LpromptScan
    cmp qword ptr [rdi+0x10], 0
    je .LpromptScan
    cmp [rdi+0x68], r13d
    jne .LpromptScan
    mov rdi, [rdi+0x70]
    test rdi, rdi
    je .LpromptBack
    cmp qword ptr [rdi+0x10], 0
    je .LpromptBack
    xor esi, esi
    call GetTransform
    test rax, rax
    je .LpromptBack
    mov [r15+0x70], rax
.LpromptBack:
    mov rax, r15
    pop r15
    pop r13
    pop r12
    ret


.section .modal,"ax"
# OptionsGUI keeps the native menu and all of its settings. Extend only
# the control flow taken after the native inputs have been checked.
options_press:
    push rbx
    mov ebx, esi
    call UsualButton
    mov esi, ebx
    pop rbx
    test al, al
    jne .LoptionBack
options_partner:
    push rbx
    mov ebx, esi
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LoptionNone
    call party_array
    test rax, rax
    je .LoptionMap
    mov esi, 2
    call try_pause
    test al, al
    jne .LoptionDone
    mov esi, 3
    call try_pause
    jmp .LoptionDone
.LoptionMap:
    mov esi, ebx
    xor edx, edx
    pop rbx
    jmp map_panel_button
.LoptionNone:
    xor eax, eax
.LoptionDone:
    pop rbx
.LoptionBack:
    ret

.section .options_up,"ax"
    jmp options_up_tail
.section .modal,"ax"
options_up_tail:
    movsxd rax, dword ptr [r12+0x18]
    inc r13
    cmp r13, rax
    jl OptionUpLoop
    mov esi, 16
    call options_partner
    test al, al
    jne OptionUpApply
    jmp OptionUpContinue

.section .options_down,"ax"
    jmp options_down_tail
.section .modal,"ax"
options_down_tail:
    movsxd rax, dword ptr [r12+0x18]
    inc r13
    cmp r13, rax
    jl OptionDownLoop
    mov esi, 19
    call options_partner
    test al, al
    jne OptionDownApply
    jmp OptionDownContinue

.section .options_right,"ax"
    jmp options_right_tail
.section .modal,"ax"
options_right_tail:
    movsxd rax, dword ptr [r12+0x18]
    inc r13
    cmp r13, rax
    jl OptionRightLoop
    mov esi, 20
    call options_partner
    test al, al
    jne OptionRightApply
    jmp OptionRightContinue

.section .options_left,"ax"
    jmp options_left_tail
.section .modal,"ax"
options_left_tail:
    movsxd rax, dword ptr [r12+0x18]
    inc r13
    cmp r13, rax
    jl OptionLeftLoop
    mov esi, 18
    call options_partner
    test al, al
    jne OptionLeftApply
    jmp OptionLeftContinue
.section .options_key0,"ax"
    call options_press
.section .options_key1,"ax"
    call options_press
.section .options_key2,"ax"
    call options_press
.section .options_key3,"ax"
    jmp options_press


# After local meter and score updates, only the two console profiles
# can report a parry. Let the native caller finish its own hit response.
# Never credit an extra player's streak or achievement to someone else.
.section .parry_count,"ax"
    jmp parry_count_owner
.section .parry_chain,"ax"
    jmp parry_chain_owner
.section .modal,"ax"
parry_count_owner:
    mov r15d, [rax+0x80]
    lea ecx, [r15-2]
    cmp ecx, 1
    jbe ParryCountResume
    jmp ParryCountReport
parry_chain_owner:
    mov r15d, [rax+0x80]
    lea ecx, [r15-2]
    cmp ecx, 1
    jbe ParryChainResume
    jmp ParryChainReport

# LevelCoin.Update has two unrolled distance checks. When the first
# misses, its saved player pointer in R15 is dead until the epilogue.
# Reuse that register as a cursor for the remaining candidates.
.section .coin_start,"ax"
    jmp coin_start
.section .coin_missing,"ax"
    je coin_next
.section .coin_gone,"ax"
    je coin_next
.section .coin_far,"ax"
    jbe coin_next
.section .coin_owner,"ax"
    jmp coin_owner
.section .modal,"ax"
coin_start:
    mov r15d, 1
    mov rdi, [rip+PauseContext]
    jmp CoinSecond
coin_next:
    inc r15d
    cmp r15d, 4
    jae CoinReturn
    mov esi, r15d
    call find_extra
    test rax, rax
    je coin_next
    mov r14, rax
    mov rdi, rax
    xor esi, esi
    call IsDead
    test al, al
    jne coin_next
    # Reuse the original transform, center, distance and strict radius.
    jmp CoinDistance
coin_owner:
    mov esi, [r14+0x80]
    cmp r15d, 1
    je CoinCollect
    # The save has two profiles. Use the game's shared coin owner,
    # identical to MapCoin, and let ApplyLevelCoins credit both wallets.
    mov esi, 0x7ffffffe
    jmp CoinCollect

# The map uses the level pause interface, but its player controllers
# belong to the map. Check the native input first and keep CanPause.
.section .world_open,"ax"
    call world_pause_key
.section .world_resume,"ax"
    call world_pause_key
.section .modal,"ax"
world_pause_key:
    push rbx
    mov ebx, esi
    call OriginalKey
    test al, al
    jne .LworldReturn
    cmp ebx, 8
    je .LworldRead
    cmp ebx, 15
    jne .LworldReturn
.LworldRead:
    mov esi, ebx
    xor edx, edx
    pop rbx
    jmp map_panel_button
.LworldReturn:
    pop rbx
    ret

# Preserve both native direction loops and their selection timer. Only
# a new press by a joined map player can select the fallback branch.
.section .world_up,"ax"
    jmp world_up_tail
.section .world_down,"ax"
    jmp world_down_tail
.section .modal,"ax"
world_up_tail:
    movsxd rax, dword ptr [r12+0x18]
    inc r13
    cmp r13, rax
    jl WorldUpLoop
    mov esi, 16
    xor edx, edx
    call map_panel_button
    test al, al
    jne WorldUpApply
    jmp WorldUpContinue
world_down_tail:
    movsxd rax, dword ptr [r12+0x18]
    inc r13
    cmp r13, rax
    jl WorldDownLoop
    mov esi, 19
    xor edx, edx
    call map_panel_button
    test al, al
    jne WorldDownApply
    jmp WorldDownContinue

# ShopScene closes after each active native panel has requested exit.
# Read the same edge from either extra pad at each panel's cancel site.
# No substitution for selection, buying, inventory, or re-entry.
.section .shop_back,"ax"
    call shop_back
.section .modal,"ax"
shop_back:
    push rbx
    push r12
    push r13
    mov ebx, esi
    call Pressed
    test al, al
    jne .LshopBackReturn
    cmp ebx, 14
    jne .LshopBackNone
    cmp dword ptr [r15+0x108], 1
    jne .LshopBackNone
    cmp byte ptr [r15+0x138], 0
    jne .LshopBackNone
    xor edi, edi
    xor esi, esi
    call Interrupting
    test al, al
    jne .LshopBackNone
    mov rax, [rip+ManagerType]
    test rax, rax
    je .LshopBackNone
    mov rax, [rax+0xa0]
    test rax, rax
    je .LshopBackNone
    movzx r12d, byte ptr [rax+0x2d]
    and r12d, 12
    je .LshopBackNone
    mov ebx, 2
.LshopBackRead:
    bt r12d, ebx
    jnc .LshopBackNext
    xor edi, edi
    mov esi, ebx
    xor edx, edx
    call GetPlayerInput
    test rax, rax
    je .LshopBackNext
    mov r13, rax
    mov rdi, [rax+0x38]
    test rdi, rdi
    je .LshopBackNext
    xor esi, esi
    call JoystickCount
    test eax, eax
    jle .LshopBackNext
    mov rdi, r13
    mov esi, 14
    xor edx, edx
    call Pressed
    test al, al
    jne .LshopBackReturn
.LshopBackNext:
    inc ebx
    cmp ebx, 4
    jb .LshopBackRead
.LshopBackNone:
    xor eax, eax
.LshopBackReturn:
    pop r13
    pop r12
    pop rbx
    ret

# Both native P1 paths and the initial P2 call pass Level in R15.
# Preserve all arguments other than the packed XY vector in XMM0.
.section .modal,"ax"
.global initial_player
initial_player:
    test edx, edx
    jne CreatePlayer
    push rcx
    call ground_position
    pop rcx
    jmp CreatePlayer

# R15 = Level, ESI = slot. Preserve XMM1 (the live anchor's depth).
# A slot's rank counts higher numbered participants, independent of skins.
ground_position:
    cmp dword ptr [r15+0x6c], 0
    jne .LgroundReturn
    # Match the three categories accepted by choose_count.
    cmp dword ptr [r15+0x68], 2
    ja .LgroundReturn
    cmp byte ptr [r15+0x70], 0
    je .LgroundReturn
    test byte ptr [r15+0xd7], 1
    jne .LgroundReturn
    mov rax, [r15+0xb0]
    test rax, rax
    je .LgroundReturn
    cmp dword ptr [rax+0x18], 4
    jne .LgroundReturn
    mov r11, [r15+0x80]
    test r11, r11
    je .LgroundReturn
    mov rax, [rip+ManagerType]
    test rax, rax
    je .LgroundReturn
    mov rax, [rax+0xa0]
    test rax, rax
    je .LgroundReturn
    movzx r8d, byte ptr [rax+0x2d]
    and r8d, 12
    jz .LgroundReturn
    or r8d, 1
    cmp byte ptr [rax+8], 0
    je .LgroundMembers
    or r8d, 2
.LgroundMembers:
    bt r8d, esi
    jnc .LgroundReturn
    popcnt r9d, r8d
    lea ecx, [rsi+1]
    shr r8d, cl
    popcnt r8d, r8d

    # Read the original per-scene coordinates without changing the level.
    # Reject missing pitch and non-finite positions before using them.
    movq xmm2, qword ptr [r11+0x10]
    movq xmm3, qword ptr [r11+0x18]
    movaps xmm4, xmm2
    movlhps xmm4, xmm3
    pslld xmm4, 1
    psrld xmm4, 24
    pcmpeqd xmm5, xmm5
    psrld xmm5, 24
    pcmpeqd xmm4, xmm5
    movmskps eax, xmm4
    test eax, eax
    jne .LgroundReturn
    ucomiss xmm2, xmm3
    je .LgroundReturn
    movq r10, xmm3
    cmp r10, qword ptr [rip+.LdogfightRear]
    jne .LgroundStatic
    cmp esi, 2
    jae .LdeckPassenger
.LgroundStatic:
    cmp r9d, 2
    je .LgroundPair
    cmp r10, qword ptr [rip+.LhiveRear]
    je .LhiveStart
    cmp r10, qword ptr [rip+.LdragonRear]
    je .LcloudStart

    # Start at the rear point and advance one full native stride per rank.
    # Identify short or stepped platforms by their unique EU start points.
    subss xmm2, xmm3
    cvtsi2ss xmm4, r8d
    cmp r10, qword ptr [rip+.LdogfightRear]
    je .LdogfightGround
    cmp r9d, 4
    jne .LgroundAlternating
    # The kitchen starts facing left. Shift the row one stride inward
    # so the first player clears the left boundary and the last stays
    # on the kitchen floor, away from the basement opening.
    cmp dword ptr [r15+0x68], 1
    jne .LcheckTrain
    cmp r10, qword ptr [rip+.LkitchenRear]
    je .LshiftRow
.LcheckTrain:
    cmp r10, qword ptr [rip+.LtrainRear]
    jne .LcheckAshtray
.LshiftRow:
    subss xmm3, xmm2
    jmp .LgroundPlace
.LcheckAshtray:
    cmp r10, qword ptr [rip+.LcigarRear]
    jne .LgroundAlternating
    subss xmm3, dword ptr [rip+.LashtrayShift]
    jmp .LgroundPlace
.LgroundAlternating:
    test r8b, 1
    jz .LgroundPlace
    movq xmm5, qword ptr [r11+0x10]
    movss xmm5, xmm3
    movaps xmm3, xmm5
    jmp .LgroundPlace
.LdogfightGround:
    # The moving biplane deck spans 574 units. Three fit at full pitch
    # after centering. Four need two interleaved pairs a half step apart.
    cmp r9d, 4
    jne .LcenterThree
    mov eax, r8d
    and eax, 1
    cvtsi2ss xmm4, eax
    cmp r8d, 2
    jb .LgroundPlace
    addss xmm4, dword ptr [rip+.LhalfStride]
    jmp .LgroundPlace
.LcenterThree:
    subss xmm4, dword ptr [rip+.LhalfStride]
.LgroundPlace:
    mulss xmm4, xmm2
    addss xmm3, xmm4
    movq xmm0, xmm3
.LgroundReturn:
    ret
.LgroundPair:
    movq xmm0, xmm3
    test r8d, r8d
    jz .LgroundReturn
    movq xmm0, xmm2
    ret

# The first two actors ride the plane during the intro. Later actors
# enter after Level.Started, so use P1's current center, including Y.
# Never apply a P1-relative offset to a different living anchor.
.LdeckPassenger:
    cmp r14, [r13+0x20]
    jne .LgroundReturn
    subss xmm2, xmm3
    # Two or three riders use whole strides from the front. With four,
    # the native pair rides the wing while the join effects finish.
    # Lead both contacts by 0.30 strides (estimated from a console capture)
    # to land half a stride behind P1 and P2. Keep the native pair fixed.
    mov eax, r9d
    dec eax
    sub eax, r8d
    cvtsi2ss xmm4, eax
    cmp r9d, 4
    jne .LdeckOffset
    subss xmm4, dword ptr [rip+.LdeckJoinBias]
.LdeckOffset:
    mulss xmm4, xmm2
    subss xmm0, xmm4
    ret

# Keep the native pair away from the queen during the opening. The
# third player uses the next upper ledge. The fourth uses the ledge
# one full row above P1, away from the rising honey.
.LhiveStart:
    mov eax, r9d
    dec eax
    sub eax, r8d
    movq xmm0, xmm2
    test eax, eax
    jz .LgroundReturn
    movq xmm0, xmm3
    cmp eax, 1
    je .LgroundReturn
    cmp eax, 3
    je .LhiveUpper
    subss xmm2, xmm3
    addss xmm0, xmm2
    addss xmm0, xmm2
    ret
.LhiveUpper:
    movq xmm0, qword ptr [rip+.LhiveAboveP1]
    ret

# Leave the far right cloud clear of players during the dragon's intro.
# Index the active slots from last to first. The last player takes the
# lower rear cloud. With four, P1 takes the lower front cloud, preserving
# the original 265-unit horizontal distance from P2.
.LcloudStart:
    lea rax, [rip+.LcloudThree]
    cmp r9d, 3
    je .LcloudRead
    lea rax, [rip+.LcloudFour]
.LcloudRead:
    movq xmm0, [rax+r8*8]
    ret
.LkitchenRear:  .float -255.4, 0
.LtrainRear:    .float -450, -250
.LcigarRear:    .float -490, -100
.LhiveRear:     .float -575, 45
.LdragonRear:   .float -495, -150
.LdogfightRear: .float -604.3, -171.6
.LcloudThree:   .float -230, -238, -230, 30, 35, 170
.LcloudFour:    .float -230, -238, 35, 170, -175, 33, 90, -183
.LashtrayShift: .float 118
.LhiveAboveP1:  .float -405, 160
.LdeckJoinBias: .float 1.8
.LhalfStride:   .float 0.5
