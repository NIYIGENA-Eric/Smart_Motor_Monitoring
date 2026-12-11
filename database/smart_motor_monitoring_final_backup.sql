-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 10, 2026 at 09:48 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `smart_motor_monitoring`
--

-- --------------------------------------------------------

--
-- Table structure for table `sessions`
--

CREATE TABLE `sessions` (
  `session_id` int(11) NOT NULL,
  `session_name` varchar(100) NOT NULL,
  `condition_label` enum('STABLE','DISTURBED') NOT NULL,
  `started_at_utc` datetime NOT NULL,
  `ended_at_utc` datetime DEFAULT NULL,
  `notes` text DEFAULT NULL,
  `created_at_utc` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `sessions`
--

INSERT INTO `sessions` (`session_id`, `session_name`, `condition_label`, `started_at_utc`, `ended_at_utc`, `notes`, `created_at_utc`) VALUES
(1, 'CALIBRATION_1', 'STABLE', '2026-12-10 15:54:23', '2026-12-10 15:55:25', 'Preliminary sensor calibration. Excluded from AI training.', '2026-12-10 17:54:23'),
(2, 'CALIBRATION_2', 'STABLE', '2026-12-10 15:55:37', '2026-12-10 15:56:37', 'Preliminary sensor calibration. Excluded from AI training.', '2026-12-10 17:55:37'),
(3, 'STABLE_01', 'STABLE', '2026-12-10 16:16:23', '2026-12-10 16:17:23', '60-second stationary baseline recording.', '2026-12-10 18:16:23'),
(4, 'STABLE_02', 'STABLE', '2026-12-10 16:27:38', '2026-12-10 16:28:40', '60-second stationary baseline recording.', '2026-12-10 18:27:38'),
(5, 'CALIBRATION_3', 'STABLE', '2026-12-10 16:48:43', '2026-12-10 16:49:44', '60-second stationary baseline recording. | Excluded from AI training due to sampling-rate anomaly.', '2026-12-10 18:48:43'),
(6, 'STABLE_03', 'STABLE', '2026-12-10 16:57:52', '2026-12-10 16:58:52', '60-second stationary baseline recording. ESP8266 sampling interval approximately 2 seconds.', '2026-12-10 18:57:52'),
(7, 'STABLE_04', 'STABLE', '2026-12-10 17:02:00', '2026-12-10 17:03:00', '60-second stationary baseline recording. ESP8266 sampling interval approximately 2 seconds.', '2026-12-10 19:02:00'),
(8, 'STABLE_05', 'STABLE', '2026-12-10 17:03:10', '2026-12-10 17:04:12', '60-second stationary baseline recording. ESP8266 sampling interval approximately 2 seconds.', '2026-12-10 19:03:10'),
(9, 'STABLE_06', 'STABLE', '2026-12-10 17:04:22', '2026-12-10 17:05:24', '60-second stationary baseline recording. ESP8266 sampling interval approximately 2 seconds.', '2026-12-10 19:04:22'),
(10, 'DISTURBED_01', 'DISTURBED', '2026-12-10 17:08:35', '2026-12-10 17:09:36', '60-second controlled tabletop vibration test. Gentle repeated tapping near SW-420.', '2026-12-10 19:08:35'),
(11, 'DISTURBED_02', 'DISTURBED', '2026-12-10 17:09:49', '2026-12-10 17:10:50', '60-second controlled tabletop vibration test. Gentle repeated tapping near SW-420.', '2026-12-10 19:09:49'),
(12, 'DISTURBED_03', 'DISTURBED', '2026-12-10 17:10:57', '2026-12-10 17:11:58', '60-second controlled tabletop vibration test. Gentle repeated tapping near SW-420.', '2026-12-10 19:10:57'),
(13, 'DISTURBED_04', 'DISTURBED', '2026-12-10 17:14:32', '2026-12-10 17:15:32', '60-second controlled tabletop vibration test. Gentle tapping near SW-420; DS18B20 left untouched.', '2026-12-10 19:14:32'),
(14, 'DISTURBED_05', 'DISTURBED', '2026-12-10 17:15:44', '2026-12-10 17:16:44', '60-second controlled tabletop vibration test. Gentle tapping near SW-420; DS18B20 left untouched.', '2026-12-10 19:15:44'),
(15, 'DISTURBED_06', 'DISTURBED', '2026-12-10 17:16:56', '2026-12-10 17:17:58', '60-second controlled tabletop vibration test. Gentle tapping near SW-420; DS18B20 left untouched.', '2026-12-10 19:16:56');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `sessions`
--
ALTER TABLE `sessions`
  ADD PRIMARY KEY (`session_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `sessions`
--
ALTER TABLE `sessions`
  MODIFY `session_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
