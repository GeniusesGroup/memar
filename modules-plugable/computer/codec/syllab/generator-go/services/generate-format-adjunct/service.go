/* For license and copyright information please see the LEGAL file in the code repository */

package generator

import (
	"encoding/binary"
	"errors"
)

var (
	errInvalidNumberWidth = errors.New("invalid Syllab whole-number width")
	errNumberOverflow     = errors.New("Syllab whole number does not fit its width")
	errInvalidByteOrder   = errors.New("unsupported Syllab byte order")
	errSpanOutsideBuffer  = errors.New("Syllab span is outside the buffer")
)

func ReadWhole(source []byte, index uint64, width uint8, order binary.ByteOrder) (uint64, error) {
	if width == 0 || width > 8 {
		return 0, errInvalidNumberWidth
	}
	if !containsSpan(source, index, uint64(width)) {
		return 0, errSpanOutsideBuffer
	}
	littleEndian, err := byteOrderDirection(order)
	if err != nil {
		return 0, err
	}
	start := int(index)
	var value uint64
	if littleEndian {
		for i := 0; i < int(width); i++ {
			value |= uint64(source[start+i]) << (8 * i)
		}
		return value, nil
	}
	for i := 0; i < int(width); i++ {
		value = (value << 8) | uint64(source[start+i])
	}
	return value, nil
}

func WriteWhole(destination []byte, index uint64, width uint8, order binary.ByteOrder, value uint64) error {
	if width == 0 || width > 8 {
		return errInvalidNumberWidth
	}
	if !containsSpan(destination, index, uint64(width)) {
		return errSpanOutsideBuffer
	}
	if width < 8 && value >= uint64(1)<<(8*width) {
		return errNumberOverflow
	}
	littleEndian, err := byteOrderDirection(order)
	if err != nil {
		return err
	}
	start := int(index)
	if littleEndian {
		for i := 0; i < int(width); i++ {
			destination[start+i] = byte(value >> (8 * i))
		}
		return nil
	}
	for i := 0; i < int(width); i++ {
		destination[start+int(width)-1-i] = byte(value >> (8 * i))
	}
	return nil
}

func CheckSpan(buffer []byte, index uint64, length uint64) error {
	if !containsSpan(buffer, index, length) {
		return errSpanOutsideBuffer
	}
	return nil
}

func ReadSpan(source []byte, index uint64, length uint64) ([]byte, error) {
	if !containsSpan(source, index, length) {
		return nil, errSpanOutsideBuffer
	}
	start := int(index)
	end := start + int(length)
	return source[start:end:end], nil
}

func WriteSpan(destination []byte, heapIndex uint64, value []byte) (freeHeapIndex uint64, err error) {
	length := uint64(len(value))
	if !containsSpan(destination, heapIndex, length) {
		return heapIndex, errSpanOutsideBuffer
	}
	start := int(heapIndex)
	freeHeapIndex = heapIndex + length
	copy(destination[start:int(freeHeapIndex)], value)
	return freeHeapIndex, nil
}

func AddWhole(left uint64, right uint64) (uint64, error) {
	if right > ^uint64(0)-left {
		return 0, errNumberOverflow
	}
	return left + right, nil
}

func containsSpan(buffer []byte, index uint64, length uint64) bool {
	bufferLength := uint64(len(buffer))
	return index <= bufferLength && length <= bufferLength-index
}

func byteOrderDirection(order binary.ByteOrder) (bool, error) {
	if order == nil {
		return false, errInvalidByteOrder
	}
	var encoded [8]byte
	order.PutUint64(encoded[:], 0x0102030405060708)
	if encoded[0] == 0x08 && encoded[7] == 0x01 {
		return true, nil
	}
	if encoded[0] == 0x01 && encoded[7] == 0x08 {
		return false, nil
	}
	return false, errInvalidByteOrder
}
