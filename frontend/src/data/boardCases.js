import originalImg from '../assets/board/original.jpg';
import c1CropImg from '../assets/board/c1-crop.jpg';
import c2MirrorImg from '../assets/board/c2-mirror.jpg';
import c3JpegImg from '../assets/board/c3-jpeg.jpg';
import c4ScreenshotImg from '../assets/board/c4-screenshot.jpg';
import c5SharpenImg from '../assets/board/c5-sharpen.jpg';
import c6OtherImg from '../assets/board/c6-other.jpg';

export const BOARD_ORIGINAL = {
  title: 'Bridge (original)',
  image: originalImg,
  shaShort: '4c5b1ab77a',
  registeredLabel: 'Registered, example',
};

export const BOARD_CASES = [
  {
    id: 'c1',
    label: 'Cropped to 80%',
    image: c1CropImg,
    classification: 'TIER1',
    measurements: {
      matched: 979,
      residualPx: 2.0,
      changedFrac: 0.0,
    },
    note: 'Center crop aligns to the original with tight pixel agreement across the remaining frame.',
  },
  {
    id: 'c2',
    label: 'Mirrored',
    image: c2MirrorImg,
    classification: 'TIER1',
    measurements: {
      matched: 2146,
      residualPx: 1.0,
      changedFrac: 0.0,
    },
    note: 'Horizontal flip is recovered during alignment; unchanged regions match pixel for pixel.',
  },
  {
    id: 'c3',
    label: 'JPEG quality 10',
    image: c3JpegImg,
    classification: 'TIER1',
    measurements: {
      matched: 978,
      residualPx: 4.0,
      changedFrac: 0.0,
    },
    note: 'Heavy JPEG compression softens fine detail, yet aligned pixels remain within the evidence threshold.',
  },
  {
    id: 'c4',
    label: 'Screenshot',
    image: c4ScreenshotImg,
    classification: 'TIER1',
    measurements: {
      matched: 975,
      residualPx: 2.0,
      changedFrac: 0.0,
    },
    note: 'Screen-captured frame aligns cleanly back to the registered original.',
  },
  {
    id: 'c5',
    label: 'Sharpened',
    image: c5SharpenImg,
    classification: 'RELATED_DIFFERENT_CAPTURE',
    measurements: {
      matched: 679,
      residualPx: 5.0,
      changedFrac: 0.0,
    },
    note: 'Points align, but the median residual exceeds the pixel-evidence threshold, so it is held as a lead for human review.',
  },
  {
    id: 'c6',
    label: 'A different photo',
    image: c6OtherImg,
    classification: null,
    measurements: null,
    note: 'No geometric alignment found.',
  },
];
