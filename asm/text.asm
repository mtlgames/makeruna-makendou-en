; English text engine. build.py assembles this onto the ROM after tools/romparts.py has put the text in.
; Why and how: docs/re/text.md "English engine". Hooks replace whole instructions, listed there too.
; tools/debug/warp.lua hooks DrawLetter ($1E:DEEB) and the original addresses $B70A, $B726, $B750: keep them in place.
lorom

; ---- dialogue: a code $0120-$017E is an ASCII letter, drawn proportionally; $0000-$00FF stay Japanese glyphs
org $1E906D
	jmp Latin			; was LDA $0D9C

; ---- boss speech bubbles: 20 columns inside instead of 10, growing to the left; the tail stays where it was
org $1EB67B
	jsr BubbleBox		; was LDA #$30E6
org $1EB6C0
	jsr BubbleClear		; was LDA #$0000
org $1EB70A
	jsr BubbleLine		; was JSR $B727 (a BRA to $B73F)
org $1EB735
	lda #$0004			; frames a character, was 6: English has about twice as many

org $1EDEEB
; X = letter * 16, Y = offset of its upper tile in the box buffer, $0D98 = pixels to shift right
; $34 -> buffer, $2C -> the tile to the right
DrawLetter:
.row
	lda.l LatinFont,x
	and #$00FF
	xba
	pha
	lda $0D98
	beq .shifted
	sta $30
	pla
-	lsr a
	dec $30
	bne -
	pha
.shifted
	pla					; high byte = left tile, low byte = right tile
	sta $30
	and #$FF00			; shortcut: always colour 3 ({color:0200}), every string uses it; add planes if one doesn't
	sta $32
	xba
	ora $32
	ora [$34],y
	sta [$34],y
	lda $30
	and #$00FF
	sta $32
	xba
	ora $32
	ora [$2C],y
	sta [$2C],y
	iny
	iny
	inx
	txa
	bit #$0007
	bne .row
	bit #$000F
	beq .done
	tya					; upper tile done: go on in the tile row below ($0DBC bytes a row)
	clc
	adc $0DBC
	sec
	sbc #$0010
	tay
	bra .row
.done
	rts

; from the code reader $9054: Y = address of a printable code, $0D9E is already past it.
; In a Latin line $0D9C is the pen in pixels (newlines clear it) and $0D9A stays at the line's start.
Latin:
	lda $0000,y
	cmp #$0100
	bcs .letters
	lda $0D9C
	jmp $9070
.letters
	lda #$0002			; two letters a step, so English takes as long as the Japanese
	sta $0DB8
.next
	lda $0000,y
	and #$00FF
	sec
	sbc #$0020
	tax
	lda.l LatinWidth,x
	and #$00FF
	clc
	adc $0D9C
	sta $30				; the pen after this letter; its last column is blank
	lda $0DBC
	lsr a				; box width in pixels
	inc a
	cmp $30
	bcs .fits
	jmp $90C0			; no room: newline, then this code again
.fits
	lda $0D9C
	and #$FFF8
	asl a
	clc
	adc $0D9A
	tay
	lda $0D9C
	and #$0007
	sta $0D98
	lda $30
	sta $0D9C
	lda #$4000			; the task loop sets both pointers again before every step
	sta $34
	lda #$4010
	sta $2C
	txa
	asl a
	asl a
	asl a
	asl a
	tax
	jsr DrawLetter
	dec $0DB8
	beq .done
	ldy $0D9E
	lda $0000,y
	cmp #$0100
	bcc .done
	cmp #$FF00
	bcs .done
	inc $0D9E
	inc $0D9E
	bra .next
.done
	pla					; like the other codes: skip the rest of $8F50
	rts

; X = tilemap offset inside a bubble's old column range -> the same row in the wide bubble
Widen:
	txa
	and #$003F
	cmp #$0018
	txa
	bcs +
	adc #$000A			; Mai's bubble in round 2 starts at column 8: only 5 columns to the left
+	sec
	sbc #$0014
	tax
	rts

BubbleBox:
	jsr Widen
	lda #$0013
	sta $2C
	lda #$30E6
	rts

BubbleClear:			; X is on the stack unchanged; the caller steps it to the next row
	jsr Widen
	lda #$0015
	sta $2C
	lda #$0000
	rts

BubbleLine:
	jsr Widen
	jmp $B73F

LatinWidth:
	incbin "../build/latin_width.bin"
LatinFont:
	incbin "../build/latin_font.bin"
assert pc() <= $1EFFFF
