import { useMediaQuery, useTheme } from '@mui/material';
import { useEffect, useState } from 'react';

export const useResponsive = () => {
  const theme = useTheme();
  const [deviceInfo, setDeviceInfo] = useState({});
  
  // Enhanced mobile detection using multiple approaches
  const isMobileByWidth = useMediaQuery('(max-width: 1280px)'); // Increased threshold for high-res devices
  const isMobileByOrientation = useMediaQuery('(orientation: portrait)');
  const isTouchDevice = useMediaQuery('(pointer: coarse)');
  const isHighDensity = useMediaQuery('(-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi)');
  
  // Detect iPhone Pro models specifically
  const isIPhonePro = useMediaQuery('(max-width: 430px) and (orientation: portrait) and (-webkit-min-device-pixel-ratio: 3)');
  
  // Device-specific detection
  useEffect(() => {
    const userAgent = navigator.userAgent || navigator.vendor || window.opera;
    const isIOS = /iPad|iPhone|iPod/.test(userAgent) && !window.MSStream;
    const isAndroid = /android/i.test(userAgent);
    const isSafari = /safari/i.test(userAgent) && !/chrome/i.test(userAgent);
    
    // Detect iPhone 15/16 Pro models by screen dimensions
    const isLargeIPhone = isIOS && (
      (window.screen.width === 430 && window.screen.height === 932) || // iPhone 15/16 Pro Max
      (window.screen.width === 393 && window.screen.height === 852) || // iPhone 15/16 Pro
      (window.innerWidth <= 430 && window.innerHeight >= 800)
    );
    
    setDeviceInfo({
      isIOS,
      isAndroid,  
      isSafari,
      isLargeIPhone,
      screenWidth: window.screen.width,
      screenHeight: window.screen.height,
      innerWidth: window.innerWidth,
      innerHeight: window.innerHeight,
      pixelRatio: window.devicePixelRatio || 1
    });
  }, []);
  
  // Combine multiple detection methods for better accuracy
  const isMobile = isMobileByWidth || 
                   (isMobileByOrientation && isTouchDevice) || 
                   deviceInfo.isLargeIPhone ||
                   (deviceInfo.isIOS && window.innerWidth <= 1024);
  
  // Standard breakpoints for reference
  const isSmallMobile = useMediaQuery('(max-width: 480px)');
  const isTablet = useMediaQuery('(min-width: 768px) and (max-width: 1024px)');
  const isDesktop = useMediaQuery('(min-width: 1025px)') && !isTouchDevice;
  
  return {
    isMobile,
    isSmallMobile,
    isTablet, 
    isDesktop,
    isIPhonePro,
    isHighDensity,
    deviceInfo,
    // Legacy support for existing code
    isMobileByBreakpoint: useMediaQuery(theme.breakpoints.down('lg'))
  };
};
