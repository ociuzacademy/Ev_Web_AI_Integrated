-- phpMyAdmin SQL Dump
-- version 5.2.0
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1:3306
-- Generation Time: May 30, 2024 at 09:41 AM
-- Server version: 8.0.31
-- PHP Version: 8.0.26

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_ev`
--

-- --------------------------------------------------------

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE IF NOT EXISTS `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE IF NOT EXISTS `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissions_group_id_b120cbf9` (`group_id`),
  KEY `auth_group_permissions_permission_id_84c5c92e` (`permission_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE IF NOT EXISTS `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  KEY `auth_permission_content_type_id_2f476e4b` (`content_type_id`)
) ENGINE=MyISAM AUTO_INCREMENT=149 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add log entry', 1, 'add_logentry'),
(2, 'Can change log entry', 1, 'change_logentry'),
(3, 'Can delete log entry', 1, 'delete_logentry'),
(4, 'Can view log entry', 1, 'view_logentry'),
(5, 'Can add permission', 2, 'add_permission'),
(6, 'Can change permission', 2, 'change_permission'),
(7, 'Can delete permission', 2, 'delete_permission'),
(8, 'Can view permission', 2, 'view_permission'),
(9, 'Can add group', 3, 'add_group'),
(10, 'Can change group', 3, 'change_group'),
(11, 'Can delete group', 3, 'delete_group'),
(12, 'Can view group', 3, 'view_group'),
(13, 'Can add user', 4, 'add_user'),
(14, 'Can change user', 4, 'change_user'),
(15, 'Can delete user', 4, 'delete_user'),
(16, 'Can view user', 4, 'view_user'),
(17, 'Can add content type', 5, 'add_contenttype'),
(18, 'Can change content type', 5, 'change_contenttype'),
(19, 'Can delete content type', 5, 'delete_contenttype'),
(20, 'Can view content type', 5, 'view_contenttype'),
(21, 'Can add session', 6, 'add_session'),
(22, 'Can change session', 6, 'change_session'),
(23, 'Can delete session', 6, 'delete_session'),
(24, 'Can view session', 6, 'view_session'),
(25, 'Can add booking id reference', 7, 'add_bookingidreference'),
(26, 'Can change booking id reference', 7, 'change_bookingidreference'),
(27, 'Can delete booking id reference', 7, 'delete_bookingidreference'),
(28, 'Can view booking id reference', 7, 'view_bookingidreference'),
(29, 'Can add delivery boy', 8, 'add_deliveryboy'),
(30, 'Can change delivery boy', 8, 'change_deliveryboy'),
(31, 'Can delete delivery boy', 8, 'delete_deliveryboy'),
(32, 'Can view delivery boy', 8, 'view_deliveryboy'),
(33, 'Can add tbl_cart', 9, 'add_tbl_cart'),
(34, 'Can change tbl_cart', 9, 'change_tbl_cart'),
(35, 'Can delete tbl_cart', 9, 'delete_tbl_cart'),
(36, 'Can view tbl_cart', 9, 'view_tbl_cart'),
(37, 'Can add tbl_category', 10, 'add_tbl_category'),
(38, 'Can change tbl_category', 10, 'change_tbl_category'),
(39, 'Can delete tbl_category', 10, 'delete_tbl_category'),
(40, 'Can view tbl_category', 10, 'view_tbl_category'),
(41, 'Can add tbl_feedback_rating', 11, 'add_tbl_feedback_rating'),
(42, 'Can change tbl_feedback_rating', 11, 'change_tbl_feedback_rating'),
(43, 'Can delete tbl_feedback_rating', 11, 'delete_tbl_feedback_rating'),
(44, 'Can view tbl_feedback_rating', 11, 'view_tbl_feedback_rating'),
(45, 'Can add tbl_investor', 12, 'add_tbl_investor'),
(46, 'Can change tbl_investor', 12, 'change_tbl_investor'),
(47, 'Can delete tbl_investor', 12, 'delete_tbl_investor'),
(48, 'Can view tbl_investor', 12, 'view_tbl_investor'),
(49, 'Can add tbl_notifications', 13, 'add_tbl_notifications'),
(50, 'Can change tbl_notifications', 13, 'change_tbl_notifications'),
(51, 'Can delete tbl_notifications', 13, 'delete_tbl_notifications'),
(52, 'Can view tbl_notifications', 13, 'view_tbl_notifications'),
(53, 'Can add tbl_order', 14, 'add_tbl_order'),
(54, 'Can change tbl_order', 14, 'change_tbl_order'),
(55, 'Can delete tbl_order', 14, 'delete_tbl_order'),
(56, 'Can view tbl_order', 14, 'view_tbl_order'),
(57, 'Can add tbl_register', 15, 'add_tbl_register'),
(58, 'Can change tbl_register', 15, 'change_tbl_register'),
(59, 'Can delete tbl_register', 15, 'delete_tbl_register'),
(60, 'Can view tbl_register', 15, 'view_tbl_register'),
(61, 'Can add tbl_service', 16, 'add_tbl_service'),
(62, 'Can change tbl_service', 16, 'change_tbl_service'),
(63, 'Can delete tbl_service', 16, 'delete_tbl_service'),
(64, 'Can view tbl_service', 16, 'view_tbl_service'),
(65, 'Can add tbl_station', 17, 'add_tbl_station'),
(66, 'Can change tbl_station', 17, 'change_tbl_station'),
(67, 'Can delete tbl_station', 17, 'delete_tbl_station'),
(68, 'Can view tbl_station', 17, 'view_tbl_station'),
(69, 'Can add tbl_station_chargertypes', 18, 'add_tbl_station_chargertypes'),
(70, 'Can change tbl_station_chargertypes', 18, 'change_tbl_station_chargertypes'),
(71, 'Can delete tbl_station_chargertypes', 18, 'delete_tbl_station_chargertypes'),
(72, 'Can view tbl_station_chargertypes', 18, 'view_tbl_station_chargertypes'),
(73, 'Can add tbl_timeslot', 19, 'add_tbl_timeslot'),
(74, 'Can change tbl_timeslot', 19, 'change_tbl_timeslot'),
(75, 'Can delete tbl_timeslot', 19, 'delete_tbl_timeslot'),
(76, 'Can view tbl_timeslot', 19, 'view_tbl_timeslot'),
(77, 'Can add tbl_station_timeslot', 20, 'add_tbl_station_timeslot'),
(78, 'Can change tbl_station_timeslot', 20, 'change_tbl_station_timeslot'),
(79, 'Can delete tbl_station_timeslot', 20, 'delete_tbl_station_timeslot'),
(80, 'Can view tbl_station_timeslot', 20, 'view_tbl_station_timeslot'),
(81, 'Can add tbl_station_stocks', 21, 'add_tbl_station_stocks'),
(82, 'Can change tbl_station_stocks', 21, 'change_tbl_station_stocks'),
(83, 'Can delete tbl_station_stocks', 21, 'delete_tbl_station_stocks'),
(84, 'Can view tbl_station_stocks', 21, 'view_tbl_station_stocks'),
(85, 'Can add tbl_station_booking', 22, 'add_tbl_station_booking'),
(86, 'Can change tbl_station_booking', 22, 'change_tbl_station_booking'),
(87, 'Can delete tbl_station_booking', 22, 'delete_tbl_station_booking'),
(88, 'Can view tbl_station_booking', 22, 'view_tbl_station_booking'),
(89, 'Can add tbl_servicetypes', 23, 'add_tbl_servicetypes'),
(90, 'Can change tbl_servicetypes', 23, 'change_tbl_servicetypes'),
(91, 'Can delete tbl_servicetypes', 23, 'delete_tbl_servicetypes'),
(92, 'Can view tbl_servicetypes', 23, 'view_tbl_servicetypes'),
(93, 'Can add tbl_service_booking', 24, 'add_tbl_service_booking'),
(94, 'Can change tbl_service_booking', 24, 'change_tbl_service_booking'),
(95, 'Can delete tbl_service_booking', 24, 'delete_tbl_service_booking'),
(96, 'Can view tbl_service_booking', 24, 'view_tbl_service_booking'),
(97, 'Can add tbl_resources', 25, 'add_tbl_resources'),
(98, 'Can change tbl_resources', 25, 'change_tbl_resources'),
(99, 'Can delete tbl_resources', 25, 'delete_tbl_resources'),
(100, 'Can view tbl_resources', 25, 'view_tbl_resources'),
(101, 'Can add tbl_product', 26, 'add_tbl_product'),
(102, 'Can change tbl_product', 26, 'change_tbl_product'),
(103, 'Can delete tbl_product', 26, 'delete_tbl_product'),
(104, 'Can view tbl_product', 26, 'view_tbl_product'),
(105, 'Can add tbl_payment', 27, 'add_tbl_payment'),
(106, 'Can change tbl_payment', 27, 'change_tbl_payment'),
(107, 'Can delete tbl_payment', 27, 'delete_tbl_payment'),
(108, 'Can view tbl_payment', 27, 'view_tbl_payment'),
(109, 'Can add tbl_add_stocks', 28, 'add_tbl_add_stocks'),
(110, 'Can change tbl_add_stocks', 28, 'change_tbl_add_stocks'),
(111, 'Can delete tbl_add_stocks', 28, 'delete_tbl_add_stocks'),
(112, 'Can view tbl_add_stocks', 28, 'view_tbl_add_stocks'),
(113, 'Can add station cost', 29, 'add_stationcost'),
(114, 'Can change station cost', 29, 'change_stationcost'),
(115, 'Can delete station cost', 29, 'delete_stationcost'),
(116, 'Can view station cost', 29, 'view_stationcost'),
(117, 'Can add profit percentage entry', 30, 'add_profitpercentageentry'),
(118, 'Can change profit percentage entry', 30, 'change_profitpercentageentry'),
(119, 'Can delete profit percentage entry', 30, 'delete_profitpercentageentry'),
(120, 'Can view profit percentage entry', 30, 'view_profitpercentageentry'),
(121, 'Can add profit', 31, 'add_profit'),
(122, 'Can change profit', 31, 'change_profit'),
(123, 'Can delete profit', 31, 'delete_profit'),
(124, 'Can view profit', 31, 'view_profit'),
(125, 'Can add monthly booking', 32, 'add_monthlybooking'),
(126, 'Can change monthly booking', 32, 'change_monthlybooking'),
(127, 'Can delete monthly booking', 32, 'delete_monthlybooking'),
(128, 'Can view monthly booking', 32, 'view_monthlybooking'),
(129, 'Can add investment', 33, 'add_investment'),
(130, 'Can change investment', 33, 'change_investment'),
(131, 'Can delete investment', 33, 'delete_investment'),
(132, 'Can view investment', 33, 'view_investment'),
(133, 'Can add booking reference', 34, 'add_bookingreference'),
(134, 'Can change booking reference', 34, 'change_bookingreference'),
(135, 'Can delete booking reference', 34, 'delete_bookingreference'),
(136, 'Can view booking reference', 34, 'view_bookingreference'),
(137, 'Can add allotted work', 35, 'add_allottedwork'),
(138, 'Can change allotted work', 35, 'change_allottedwork'),
(139, 'Can delete allotted work', 35, 'delete_allottedwork'),
(140, 'Can view allotted work', 35, 'view_allottedwork'),
(141, 'Can add tbl_station_payment', 36, 'add_tbl_station_payment'),
(142, 'Can change tbl_station_payment', 36, 'change_tbl_station_payment'),
(143, 'Can delete tbl_station_payment', 36, 'delete_tbl_station_payment'),
(144, 'Can view tbl_station_payment', 36, 'view_tbl_station_payment'),
(145, 'Can add partnership_request', 37, 'add_partnership_request'),
(146, 'Can change partnership_request', 37, 'change_partnership_request'),
(147, 'Can delete partnership_request', 37, 'delete_partnership_request'),
(148, 'Can view partnership_request', 37, 'view_partnership_request');

-- --------------------------------------------------------

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
CREATE TABLE IF NOT EXISTS `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
CREATE TABLE IF NOT EXISTS `auth_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_user_id_6a12ed8b` (`user_id`),
  KEY `auth_user_groups_group_id_97559544` (`group_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
CREATE TABLE IF NOT EXISTS `auth_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permissions_user_id_a95ead1b` (`user_id`),
  KEY `auth_user_user_permissions_permission_id_1fbb5f2c` (`permission_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
CREATE TABLE IF NOT EXISTS `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint UNSIGNED NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6` (`user_id`)
) ;

-- --------------------------------------------------------

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE IF NOT EXISTS `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=MyISAM AUTO_INCREMENT=38 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(1, 'admin', 'logentry'),
(2, 'auth', 'permission'),
(3, 'auth', 'group'),
(4, 'auth', 'user'),
(5, 'contenttypes', 'contenttype'),
(6, 'sessions', 'session'),
(7, 'evcareapp', 'bookingidreference'),
(8, 'evcareapp', 'deliveryboy'),
(9, 'evcareapp', 'tbl_cart'),
(10, 'evcareapp', 'tbl_category'),
(11, 'evcareapp', 'tbl_feedback_rating'),
(12, 'evcareapp', 'tbl_investor'),
(13, 'evcareapp', 'tbl_notifications'),
(14, 'evcareapp', 'tbl_order'),
(15, 'evcareapp', 'tbl_register'),
(16, 'evcareapp', 'tbl_service'),
(17, 'evcareapp', 'tbl_station'),
(18, 'evcareapp', 'tbl_station_chargertypes'),
(19, 'evcareapp', 'tbl_timeslot'),
(20, 'evcareapp', 'tbl_station_timeslot'),
(21, 'evcareapp', 'tbl_station_stocks'),
(22, 'evcareapp', 'tbl_station_booking'),
(23, 'evcareapp', 'tbl_servicetypes'),
(24, 'evcareapp', 'tbl_service_booking'),
(25, 'evcareapp', 'tbl_resources'),
(26, 'evcareapp', 'tbl_product'),
(27, 'evcareapp', 'tbl_payment'),
(28, 'evcareapp', 'tbl_add_stocks'),
(29, 'evcareapp', 'stationcost'),
(30, 'evcareapp', 'profitpercentageentry'),
(31, 'evcareapp', 'profit'),
(32, 'evcareapp', 'monthlybooking'),
(33, 'evcareapp', 'investment'),
(34, 'evcareapp', 'bookingreference'),
(35, 'evcareapp', 'allottedwork'),
(36, 'evcareapp', 'tbl_station_payment'),
(37, 'evcareapp', 'partnership_request');

-- --------------------------------------------------------

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE IF NOT EXISTS `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=35 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2024-05-21 06:38:31.655136'),
(2, 'auth', '0001_initial', '2024-05-21 06:38:32.138494'),
(3, 'admin', '0001_initial', '2024-05-21 06:38:32.317998'),
(4, 'admin', '0002_logentry_remove_auto_add', '2024-05-21 06:38:32.320321'),
(5, 'admin', '0003_logentry_add_action_flag_choices', '2024-05-21 06:38:32.320321'),
(6, 'contenttypes', '0002_remove_content_type_name', '2024-05-21 06:38:32.400920'),
(7, 'auth', '0002_alter_permission_name_max_length', '2024-05-21 06:38:32.435294'),
(8, 'auth', '0003_alter_user_email_max_length', '2024-05-21 06:38:32.471369'),
(9, 'auth', '0004_alter_user_username_opts', '2024-05-21 06:38:32.472276'),
(10, 'auth', '0005_alter_user_last_login_null', '2024-05-21 06:38:32.504531'),
(11, 'auth', '0006_require_contenttypes_0002', '2024-05-21 06:38:32.506116'),
(12, 'auth', '0007_alter_validators_add_error_messages', '2024-05-21 06:38:32.506116'),
(13, 'auth', '0008_alter_user_username_max_length', '2024-05-21 06:38:32.551271'),
(14, 'auth', '0009_alter_user_last_name_max_length', '2024-05-21 06:38:32.592250'),
(15, 'auth', '0010_alter_group_name_max_length', '2024-05-21 06:38:32.633449'),
(16, 'auth', '0011_update_proxy_permissions', '2024-05-21 06:38:32.637784'),
(17, 'auth', '0012_alter_user_first_name_max_length', '2024-05-21 06:38:32.675531'),
(18, 'evcareapp', '0001_initial', '2024-05-21 06:38:35.079146'),
(19, 'evcareapp', '0002_allottedwork_delivery_date', '2024-05-21 06:38:35.127852'),
(20, 'evcareapp', '0003_tbl_station_booking_booking_id', '2024-05-21 06:38:35.178499'),
(21, 'evcareapp', '0004_tbl_station_payment', '2024-05-21 06:38:35.300768'),
(22, 'evcareapp', '0005_remove_tbl_station_payment_order_id_and_more', '2024-05-21 06:38:35.410921'),
(23, 'evcareapp', '0006_tbl_station_order', '2024-05-21 06:38:35.538331'),
(24, 'evcareapp', '0007_alter_tbl_station_order_booking_id', '2024-05-21 06:38:35.671815'),
(25, 'evcareapp', '0008_delete_tbl_station_order', '2024-05-21 06:38:35.671815'),
(26, 'evcareapp', '0009_tbl_station_franchise', '2024-05-21 06:38:35.770631'),
(27, 'evcareapp', '0010_alter_tbl_station_franchise', '2024-05-21 06:38:35.837451'),
(28, 'evcareapp', '0011_partnership_request', '2024-05-21 06:38:35.971975'),
(29, 'evcareapp', '0012_partnership_request_website', '2024-05-21 06:38:36.022470'),
(30, 'evcareapp', '0013_remove_partnership_request_website', '2024-05-21 06:38:36.054747'),
(31, 'evcareapp', '0014_partnership_request_status', '2024-05-21 06:38:36.095958'),
(32, 'sessions', '0001_initial', '2024-05-21 06:38:36.125315'),
(33, 'evcareapp', '0015_alter_tbl_product_brand_alter_tbl_product_name', '2024-05-27 08:11:15.198578'),
(34, 'evcareapp', '0016_alter_allottedwork_delivery_boy_and_more', '2024-05-30 08:34:03.235321');

-- --------------------------------------------------------

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
CREATE TABLE IF NOT EXISTS `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `django_session`
--

INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES
('pl3v2rgpiagg164rf9ofg99xhywk5ekg', 'eyJpZCI6NX0:1sCc7C:6azDWQ66x-MQgn_6DEYZVFlXh-T6qLM7iu_gW4UdORY', '2024-06-13 09:30:30.351264');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_allottedwork`
--

DROP TABLE IF EXISTS `evcareapp_allottedwork`;
CREATE TABLE IF NOT EXISTS `evcareapp_allottedwork` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `delivery_status` varchar(50) NOT NULL,
  `delivery_boy_id` bigint DEFAULT NULL,
  `order_id` bigint DEFAULT NULL,
  `delivery_date` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_allottedwork_delivery_boy_id_adb9fb38` (`delivery_boy_id`),
  KEY `evcareapp_allottedwork_order_id_b9248a57` (`order_id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_allottedwork`
--

INSERT INTO `evcareapp_allottedwork` (`id`, `delivery_status`, `delivery_boy_id`, `order_id`, `delivery_date`) VALUES
(1, 'Delivered', 1, 36, '2024-05-30 08:51:47.996251+00:00'),
(2, 'Delivered', 1, 34, '2024-05-30 08:51:47.996251+00:00');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_bookingidreference`
--

DROP TABLE IF EXISTS `evcareapp_bookingidreference`;
CREATE TABLE IF NOT EXISTS `evcareapp_bookingidreference` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `price` decimal(10,2) NOT NULL,
  `timestamp` datetime(6) NOT NULL,
  `booking_id` bigint NOT NULL,
  `user_id_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_bookingidreference_booking_id_238fb31a` (`booking_id`),
  KEY `evcareapp_bookingidreference_user_id_id_9d024ffa` (`user_id_id`)
) ENGINE=MyISAM AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_bookingidreference`
--

INSERT INTO `evcareapp_bookingidreference` (`id`, `price`, `timestamp`, `booking_id`, `user_id_id`) VALUES
(25, '300.00', '2024-05-29 16:56:19.610489', 25, 9),
(26, '300.00', '2024-05-29 16:56:19.630734', 26, 9);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_bookingidreference_timeslots`
--

DROP TABLE IF EXISTS `evcareapp_bookingidreference_timeslots`;
CREATE TABLE IF NOT EXISTS `evcareapp_bookingidreference_timeslots` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `bookingidreference_id` bigint NOT NULL,
  `tbl_station_timeslot_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `evcareapp_bookingidrefer_bookingidreference_id_tb_fa484f27_uniq` (`bookingidreference_id`,`tbl_station_timeslot_id`),
  KEY `evcareapp_bookingidreferenc_bookingidreference_id_656440ed` (`bookingidreference_id`),
  KEY `evcareapp_bookingidreferenc_tbl_station_timeslot_id_57dffd13` (`tbl_station_timeslot_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_bookingreference`
--

DROP TABLE IF EXISTS `evcareapp_bookingreference`;
CREATE TABLE IF NOT EXISTS `evcareapp_bookingreference` (
  `booking_reference_id` int NOT NULL AUTO_INCREMENT,
  `total_price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`booking_reference_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_bookingreference_booking_ids`
--

DROP TABLE IF EXISTS `evcareapp_bookingreference_booking_ids`;
CREATE TABLE IF NOT EXISTS `evcareapp_bookingreference_booking_ids` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `bookingreference_id` int NOT NULL,
  `bookingidreference_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `evcareapp_bookingreferen_bookingreference_id_book_ce6e8b4a_uniq` (`bookingreference_id`,`bookingidreference_id`),
  KEY `evcareapp_bookingreference__bookingreference_id_c15bf978` (`bookingreference_id`),
  KEY `evcareapp_bookingreference__bookingidreference_id_844be26d` (`bookingidreference_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_deliveryboy`
--

DROP TABLE IF EXISTS `evcareapp_deliveryboy`;
CREATE TABLE IF NOT EXISTS `evcareapp_deliveryboy` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(254) NOT NULL,
  `password` varchar(100) NOT NULL,
  `image` varchar(100) NOT NULL,
  `geographical_area` varchar(100) NOT NULL,
  `licence_number` varchar(50) NOT NULL,
  `expiry_date` date NOT NULL,
  `insurance_info` varchar(200) NOT NULL,
  `location` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_deliveryboy`
--

INSERT INTO `evcareapp_deliveryboy` (`id`, `name`, `email`, `password`, `image`, `geographical_area`, `licence_number`, `expiry_date`, `insurance_info`, `location`) VALUES
(1, 'akash', 'akash@gmail.com', '123', 'delivery_boy_images/Akash_emp_jqEoATm.jpg', 'thrissur', '234567890-987654', '2050-06-24', 'lic', '10.8796, 76.1006'),
(3, 'prithviraj', 'raju@gmail.com', '123', 'delivery_boy_images/raju_emp_l1VI13h.jpg', 'alatur', '23456789876543', '2025-05-27', 'lic', '10.8796, 76.1006'),
(4, 'Tovino', 'tovino@gmail.com', '123', 'delivery_boy_images/tovino_emp_dqLpypB.jpg', 'alatur', '23457689876543', '2024-05-27', 'lic', '10.522261, 76.202982'),
(5, 'dev', 'dev@gmail.com', '123', 'delivery_boy_images/jacky_emp_K6ghxNN.jpg', 'kottayam', '21345678876676', '2024-05-31', 'star health', '0,0');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_investment`
--

DROP TABLE IF EXISTS `evcareapp_investment`;
CREATE TABLE IF NOT EXISTS `evcareapp_investment` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `amount` decimal(10,2) NOT NULL,
  `time_period` int NOT NULL,
  `date` datetime(6) NOT NULL,
  `pay_status` varchar(100) NOT NULL,
  `maturity_date` datetime(6) DEFAULT NULL,
  `estimated_balance` decimal(10,2) DEFAULT NULL,
  `investor_id` bigint DEFAULT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_investment_investor_id_b9ac818c` (`investor_id`),
  KEY `evcareapp_investment_station_id_bb23b808` (`station_id`)
) ENGINE=MyISAM AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_investment`
--

INSERT INTO `evcareapp_investment` (`id`, `amount`, `time_period`, `date`, `pay_status`, `maturity_date`, `estimated_balance`, `investor_id`, `station_id`) VALUES
(1, '100000.00', 6, '2024-05-22 17:14:39.838020', 'paid', '2024-11-18 17:14:39.836773', '100000.00', 1, 5),
(2, '100000.00', 6, '2024-05-22 17:24:46.074842', 'paid', '2024-11-18 17:24:46.073802', '100000.00', 1, 2),
(3, '50000.00', 6, '2024-05-29 17:15:37.989742', 'paid', '2024-11-25 17:15:37.986600', '50000.00', 6, 2);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_monthlybooking`
--

DROP TABLE IF EXISTS `evcareapp_monthlybooking`;
CREATE TABLE IF NOT EXISTS `evcareapp_monthlybooking` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `month` varchar(20) NOT NULL,
  `total_revenue` varchar(20) NOT NULL,
  `year` int NOT NULL,
  `total_bookings` int NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_monthlybooking_station_id_46c28bbe` (`station_id`)
) ENGINE=MyISAM AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_monthlybooking`
--

INSERT INTO `evcareapp_monthlybooking` (`id`, `month`, `total_revenue`, `year`, `total_bookings`, `station_id`) VALUES
(1, 'May', '', 2024, 5, 6),
(2, 'May', '', 2024, 6, 4),
(3, 'May', '', 2024, 13, 1),
(4, 'May', '', 2024, 2, 9);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_partnership_request`
--

DROP TABLE IF EXISTS `evcareapp_partnership_request`;
CREATE TABLE IF NOT EXISTS `evcareapp_partnership_request` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `message` longtext NOT NULL,
  `timestamp` datetime(6) NOT NULL,
  `franchise_id` bigint NOT NULL,
  `station_id` bigint NOT NULL,
  `status` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_partnership_request_franchise_id_7e2197d0` (`franchise_id`),
  KEY `evcareapp_partnership_request_station_id_4abb1fc6` (`station_id`)
) ENGINE=MyISAM AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_partnership_request`
--

INSERT INTO `evcareapp_partnership_request` (`id`, `message`, `timestamp`, `franchise_id`, `station_id`, `status`) VALUES
(1, 'we the NMR group ofcompanies wishes to invest on you.If you are interested kindly contact us .\r\n        Sincerly  NMR group of companies\r\n\r\n\r\n\r\ns\r\n\r\n', '2024-05-22 17:09:47.770662', 1, 1, 'approved'),
(2, 'Dear Exide,\r\nWe the NMR Group of Companies would like to invest on Exide Groups. If you are interested in this kindly contact with us.\r\nSincerely,\r\n NMR  Groups\r\n', '2024-05-22 17:14:12.510920', 1, 4, 'approved'),
(3, 'we would like to invest on you. if u are interested please kindly contact with us.', '2024-05-27 08:55:07.475406', 1, 6, 'approved'),
(4, 'we  would like to invest on you', '2024-05-27 08:56:52.166548', 1, 3, 'rejected'),
(5, 'we would like to invest on you', '2024-05-29 17:14:57.195362', 6, 9, 'pending');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_profit`
--

DROP TABLE IF EXISTS `evcareapp_profit`;
CREATE TABLE IF NOT EXISTS `evcareapp_profit` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `profit_percentage` double NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_profit_station_id_baa4cb01` (`station_id`)
) ENGINE=MyISAM AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_profit`
--

INSERT INTO `evcareapp_profit` (`id`, `profit_percentage`, `station_id`) VALUES
(1, 10, 1);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_profitpercentageentry`
--

DROP TABLE IF EXISTS `evcareapp_profitpercentageentry`;
CREATE TABLE IF NOT EXISTS `evcareapp_profitpercentageentry` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `year` int NOT NULL,
  `profit` double NOT NULL,
  `profit_percentage` double NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_profitpercentageentry_station_id_2bb322b6` (`station_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_stationcost`
--

DROP TABLE IF EXISTS `evcareapp_stationcost`;
CREATE TABLE IF NOT EXISTS `evcareapp_stationcost` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `year` int UNSIGNED NOT NULL,
  `month` varchar(20) NOT NULL,
  `electricity_cost` decimal(10,2) NOT NULL,
  `maintenance_cost` decimal(10,2) NOT NULL,
  `operational_cost` decimal(10,2) NOT NULL,
  `other_expenses` decimal(10,2) DEFAULT NULL,
  `total_cost` decimal(10,2) DEFAULT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_stationcost_station_id_468d5967` (`station_id`)
) ;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_add_stocks`
--

DROP TABLE IF EXISTS `evcareapp_tbl_add_stocks`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_add_stocks` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `item` varchar(100) NOT NULL,
  `date` varchar(100) NOT NULL,
  `no_of_items` int UNSIGNED NOT NULL,
  `total_price` decimal(10,2) NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_add_stocks_station_id_7516bcde` (`station_id`)
) ;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_cart`
--

DROP TABLE IF EXISTS `evcareapp_tbl_cart`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_cart` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `quantity` varchar(100) NOT NULL,
  `date` varchar(100) NOT NULL,
  `total_price` varchar(100) NOT NULL,
  `status` varchar(100) NOT NULL,
  `product_id` bigint DEFAULT NULL,
  `user_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_cart_product_id_06d421ae` (`product_id`),
  KEY `evcareapp_tbl_cart_user_id_4b47073b` (`user_id`)
) ENGINE=MyISAM AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_cart`
--

INSERT INTO `evcareapp_tbl_cart` (`id`, `quantity`, `date`, `total_price`, `status`, `product_id`, `user_id`) VALUES
(1, '2', '2024-05-22', '10000.0', 'paid', 1, 2),
(2, '2', '2024-05-22', '5000.0', 'paid', 3, 2),
(3, '1', '2024-05-27', '2500.0', 'paid', 3, 4),
(4, '1', '2024-05-27', '2500.0', 'paid', 3, 4),
(5, '2', '2024-05-27', '10800.0', 'paid', 2, 4),
(6, '1', '2024-05-27', '2500.0', 'paid', 3, 3),
(7, '1', '2024-05-27', '5400.0', 'paid', 2, 3),
(8, '1', '2024-05-27', '5400.0', 'paid', 2, 2),
(9, '1', '2024-05-27', '5000.0', 'paid', 6, 2),
(10, '2', '2024-05-27', '10000.0', 'paid', 6, 2),
(11, '2', '2024-05-27', '5000.0', 'paid', 3, 2),
(12, '2', '2024-05-27', '5600.0', 'paid', 7, 2),
(13, '1', '2024-05-28', '2800.0', 'paid', 7, 7),
(14, '1', '2024-05-28', '5000.0', 'pending', 6, 7),
(15, '1', '2024-05-28', '999.0', 'paid', 10, 10),
(16, '1', '2024-05-28', '250.0', 'pending', 4, 10),
(17, '1', '2024-05-29', '5000.0', 'paid', 6, 9),
(18, '1', '2024-05-29', '999.0', 'paid', 10, 9),
(19, '1', '2024-05-30', '2500.0', 'paid', 3, 9),
(20, '2', '2024-05-30', '10000.0', 'paid', 6, 9),
(21, '1', '2024-05-30', '2500.0', 'paid', 3, 9),
(22, '1', '2024-05-30', '2800.0', 'paid', 7, 9),
(23, '1', '2024-05-30', '12000.0', 'paid', 13, 9);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_category`
--

DROP TABLE IF EXISTS `evcareapp_tbl_category`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_category` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `category` varchar(100) NOT NULL,
  `image` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_category`
--

INSERT INTO `evcareapp_tbl_category` (`id`, `category`, `image`) VALUES
(1, 'wheel', 'category_images/1_tyre.jpg'),
(2, 'scooty tyres', 'category_images/2_scoot tyres.jpg'),
(3, 'Battery', 'category_images/3_ev battery.jpg'),
(4, 'side mirror ', 'category_images/4_mirror.jpg'),
(5, 'oil', 'category_images/5_oil.jpg'),
(6, 'mudguard', 'category_images/6_mudfla.jpg'),
(7, 'seat cover', 'category_images/7_seat cover.jpg'),
(8, 'wiper', 'category_images/8_wiper.jpg');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_feedback_rating`
--

DROP TABLE IF EXISTS `evcareapp_tbl_feedback_rating`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_feedback_rating` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `feedback` varchar(100) NOT NULL,
  `ratings` int DEFAULT NULL,
  `date` varchar(100) NOT NULL,
  `user` varchar(100) NOT NULL,
  `utype` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_feedback_rating`
--

INSERT INTO `evcareapp_tbl_feedback_rating` (`id`, `feedback`, `ratings`, `date`, `user`, `utype`) VALUES
(1, '', 2, '2024-05-22', 'jisna@gmail.com', 'user'),
(2, 'good', 4, '2024-05-27', 'abhijith@gmail.com', 'user'),
(3, 'nice', 4, '2024-05-28', 'rahna@gmail.com', 'user'),
(4, ' good', 5, '2024-05-28', 'nusla@gmail.com', 'user'),
(5, 'good', 4, '2024-05-28', 'farhan@gmail.com', 'user'),
(6, 'average', 3, '2024-05-29', 'anjitha@gamil.com', 'user');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_investor`
--

DROP TABLE IF EXISTS `evcareapp_tbl_investor`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_investor` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `pswd` varchar(100) NOT NULL,
  `phn` varchar(100) NOT NULL,
  `plc` varchar(100) NOT NULL,
  `gender` varchar(100) NOT NULL,
  `adrs` varchar(100) NOT NULL,
  `status` varchar(100) NOT NULL,
  `location` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_investor`
--

INSERT INTO `evcareapp_tbl_investor` (`id`, `name`, `email`, `pswd`, `phn`, `plc`, `gender`, `adrs`, `status`, `location`) VALUES
(1, 'nmr', 'nmr@gmail.com', '123', '2345678909876', 'mumbai', '', '45566', 'approved', '11.1078, 76.0549'),
(2, 'bharath', 'bharath@gmail.com', '123', '2345678098765', 'kerala', '', '45566', 'approved', '11.1078, 76.0549'),
(3, 'rk assossiates', 'rk@gmail.com', '123', '4567890-098765', 'Bangalore', '', '234', 'approved', '10.522215015903532, 76.20297583502273'),
(4, 'gokul', 'gokul@gmail.com', '123', '08921634701', 'dubai', '', '789', 'rejected', '10.522340656792112, 76.20291133789776'),
(5, 'dreams', 'dreams@gmail.com', '123', '9876612345', 'hydrabad', '', '888', 'pending', '11.1078, 76.0549'),
(6, 'geoget', 'geo@gamil.com', '123', '5678909665435', 'Mumbai', '', 'kongan', 'approved', '10.8796, 78.1006');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_notifications`
--

DROP TABLE IF EXISTS `evcareapp_tbl_notifications`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_notifications` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` varchar(250) NOT NULL,
  `message` varchar(250) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `utype` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_notifications`
--

INSERT INTO `evcareapp_tbl_notifications` (`id`, `user_id`, `message`, `created_at`, `utype`) VALUES
(1, '1', 'New service booking at amr on 2024-05-24 at02:40.', '2024-05-22 16:04:25.121022', 'service'),
(2, '5', 'New service booking at zion on 2024-05-25 at04:30.', '2024-05-22 16:29:32.862988', 'service'),
(3, '1', 'New service booking at amr on 2024-05-25 at10:30.', '2024-05-22 16:34:06.061459', 'service'),
(4, '1', 'New service booking at amr on 2025-04-25 at10:50.', '2024-05-22 16:34:57.228833', 'service'),
(5, 'tbl_station object (5)', 'A new investment of 100000.00 has been made at your station.', '2024-05-22 17:15:07.686694', 'station'),
(6, 'tbl_station object (2)', 'A new investment of 100000.00 has been made at your station.', '2024-05-22 17:28:03.842789', 'station'),
(7, '5', 'New service booking at zion on 2024-05-26 at12:30.', '2024-05-22 17:39:03.091080', 'service'),
(8, '1', 'New service booking at amr on 2024-05-24 at11:30.', '2024-05-23 05:59:10.432798', 'service'),
(9, '5', 'New service booking at zion on 2024-05-27 at15:58.', '2024-05-27 07:28:34.423466', 'service'),
(10, '1', 'New service booking at amr on 2024-05-28 at15:50.', '2024-05-27 08:18:31.179842', 'service'),
(11, '5', 'Your service booking with ID 8 has been approved.', '2024-05-27 08:20:00.090481', 'user'),
(12, '5', 'Please restock tesla battery.', '2024-05-27 09:13:30.255540', 'service'),
(13, '2', 'Your service booking with ID 6 has been approved.', '2024-05-27 09:37:41.830657', 'user'),
(14, '2', 'Your service booking with ID 4 has been approved.', '2024-05-27 09:37:43.986625', 'user'),
(15, '2', 'Your service booking with ID 3 has been approved.', '2024-05-27 09:37:45.075966', 'user'),
(16, '1', 'Your service booking with ID 1 has been approved.', '2024-05-27 09:37:50.877747', 'user'),
(17, '3', 'Your service booking with ID 7 has been approved.', '2024-05-27 09:37:52.335659', 'user'),
(18, '4', 'Your service booking with ID 5 for tbl_service object (5) at zion has been approved.', '2024-05-27 09:43:30.308065', 'user'),
(19, '5', 'Your service booking with ID 8 for oil checking at amr has been approved.', '2024-05-27 09:46:14.298245', 'user'),
(20, '2', 'Your service booking with ID 6 for puncture tyre repair at amr has been approved.', '2024-05-28 06:01:56.896301', 'user'),
(21, '5', 'New service booking at zion on 2023-05-28 at15:50.', '2024-05-28 06:17:09.649255', 'service'),
(22, '1', 'New service booking at amr on 2024-05-29 at14:47.', '2024-05-28 06:18:02.221379', 'service'),
(23, '1', 'New service booking at amr on 2024-05-29 at14:00.', '2024-05-28 06:26:32.163128', 'service'),
(24, '5', 'New service booking at zion on 2024-05-30 at14:57.', '2024-05-28 06:27:58.878258', 'service'),
(25, '7', 'Your service booking with ID 9 for puncture tyre repair at zion has been approved.', '2024-05-28 13:58:46.111728', 'user'),
(26, '1', 'New service booking at amr on 2024-05-30 at21:48.', '2024-05-28 14:18:33.937237', 'service'),
(27, 'tbl_station object (2)', 'A new investment of 50000.00 has been made at your station.', '2024-05-29 17:16:04.065506', 'station'),
(28, '10', 'Your service booking with ID 13 for puncture tyre repair at amr has been approved.', '2024-05-30 07:51:00.859718', 'user'),
(29, '6', 'New service booking at Amazon on 2024-05-31 at16:26.', '2024-05-30 07:56:36.901289', 'service'),
(30, '6', 'New service booking at Amazon on 2024-05-30 at16:30.', '2024-05-30 07:57:48.131687', 'service'),
(31, 'tbl_register object (10)', 'Your service booking with ID 15 has been rejected.', '2024-05-30 08:01:45.092803', 'user'),
(32, 'tbl_register object (10)', 'Your service booking with ID 15 has been rejected.', '2024-05-30 08:02:44.833642', 'user');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_order`
--

DROP TABLE IF EXISTS `evcareapp_tbl_order`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_order` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `total` varchar(30) NOT NULL,
  `date` varchar(100) NOT NULL,
  `time` varchar(100) NOT NULL,
  `payment_status` varchar(30) NOT NULL,
  `order_id` varchar(100) NOT NULL,
  `order_status` varchar(30) NOT NULL,
  `cart_id_id` bigint DEFAULT NULL,
  `delivery_boy_id` bigint DEFAULT NULL,
  `product_id_id` bigint DEFAULT NULL,
  `user_id_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_order_cart_id_id_c84c3adb` (`cart_id_id`),
  KEY `evcareapp_tbl_order_delivery_boy_id_5bba7157` (`delivery_boy_id`),
  KEY `evcareapp_tbl_order_product_id_id_88c4c161` (`product_id_id`),
  KEY `evcareapp_tbl_order_user_id_id_7d520257` (`user_id_id`)
) ENGINE=MyISAM AUTO_INCREMENT=42 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_order`
--

INSERT INTO `evcareapp_tbl_order` (`id`, `total`, `date`, `time`, `payment_status`, `order_id`, `order_status`, `cart_id_id`, `delivery_boy_id`, `product_id_id`, `user_id_id`) VALUES
(40, '2850', '2024-05-30', '14:56:13', 'paid', '1559426053', 'Not Delivered', 22, NULL, 7, 9),
(41, '12050', '2024-05-30', '14:56:54', 'paid', '1389923411', 'Not Delivered', 23, NULL, 13, 9),
(36, '12550', '2024-05-30', '13:35:39', 'paid', '1940659282', 'Delivered', 20, 1, 3, 9),
(34, '6049', '2024-05-29', '22:28:33', 'paid', '1081393328', 'Not Delivered', 18, 1, 6, 9),
(33, '1049', '2024-05-28', '19:50:45', 'paid', '8373327729', 'Not Delivered', 15, NULL, 10, 10),
(32, '2850', '2024-05-28', '11:50:36', 'paid', '2670994920', 'Not Delivered', 13, NULL, 7, 7),
(35, '6049', '2024-05-29', '22:28:33', 'paid', '1081393328', 'Not Delivered', 18, NULL, 10, 9),
(38, '2550', '2024-05-30', '13:37:06', 'paid', '4175940690', 'Not Delivered', 21, NULL, 3, 9),
(37, '12550', '2024-05-30', '13:35:39', 'paid', '1940659282', 'Not Delivered', 20, NULL, 6, 9),
(39, '2850', '2024-05-30', '14:54:57', 'paid', '6570658743', 'Not Delivered', 22, NULL, 7, 9);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_payment`
--

DROP TABLE IF EXISTS `evcareapp_tbl_payment`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_payment` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `date` varchar(100) NOT NULL,
  `total_amt` varchar(100) NOT NULL,
  `card_name` varchar(100) NOT NULL,
  `card_number` varchar(100) NOT NULL,
  `card_date` varchar(100) NOT NULL,
  `card_cvv` varchar(100) NOT NULL,
  `card_expdate` varchar(100) NOT NULL,
  `pay_status` varchar(100) NOT NULL,
  `order_id_id` bigint DEFAULT NULL,
  `user_id_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_payment_order_id_id_a0c94d1c` (`order_id_id`),
  KEY `evcareapp_tbl_payment_user_id_id_4dd177a8` (`user_id_id`)
) ENGINE=MyISAM AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_payment`
--

INSERT INTO `evcareapp_tbl_payment` (`id`, `date`, `total_amt`, `card_name`, `card_number`, `card_date`, `card_cvv`, `card_expdate`, `pay_status`, `order_id_id`, `user_id_id`) VALUES
(1, '', '', 'vgfh', '999999999999', '1988', '123', '', 'paid', 10, 4),
(2, '', '', 'vgfh', '999999999999', '1988', '123', '', 'paid', 11, 4),
(3, '', '', 'ahbhijith', '123456789009', '2040', '373', '', 'paid', 12, 3),
(4, '', '', 'abhijith', '123456789087', '2040', '123', '', 'paid', 13, 3),
(5, '', '', 'jisna', '999999999999', '1988', '123', '', 'paid', 14, 2),
(6, '', '', 'jisna', '999999999999', '1988', '123', '', 'paid', 15, 2),
(7, '', '', 'jeena', '999999999999', '1988', '123', '', 'paid', 24, 2),
(8, '', '', 'jeena', '999999999999', '1988', '123', '', 'paid', 25, 2),
(9, '', '', 'jisna', '677777777777', '1988', '123', '', 'paid', 26, 2),
(10, '', '', 'jisna', '677777777777', '1988', '123', '', 'paid', 27, 2),
(11, '', '', 'jee', '988888888888', '1988', '123', '', 'paid', 28, 2),
(12, '', '', 'jee', '988888888888', '1988', '123', '', 'paid', 29, 2),
(13, '', '', 'jeena', '999999999999', '1988', '123', '', 'paid', 30, 2),
(14, '', '', 'jeena', '999999999999', '1988', '123', '', 'paid', 31, 2),
(15, '', '', 'Rahna', '1`2345678908', '882035', '355', '', 'paid', 32, 7),
(16, '', '', 'farhan', '456789321344', '2035', '123', '', 'paid', 33, 10),
(17, '', '', 'anjitha', '23456789', '2035', '382', '', 'paid', 34, 9),
(18, '', '', 'anjitha', '23456789', '2035', '382', '', 'paid', 35, 9),
(19, '', '', 'dev', '888888888888', '1988', '123', '', 'paid', 36, 9),
(20, '', '', 'dev', '888888888888', '1988', '123', '', 'paid', 37, 9),
(21, '', '', 'hvgvgv', '999999999999', '1988', '123', '', 'paid', 40, 9),
(22, '', '', 'gvgf', '999999999999', '1988', '123', '', 'paid', 41, 9);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_product`
--

DROP TABLE IF EXISTS `evcareapp_tbl_product`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_product` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(250) NOT NULL,
  `brand` varchar(250) NOT NULL,
  `description` longtext NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `image` varchar(100) NOT NULL,
  `stock` int NOT NULL,
  `available` tinyint(1) NOT NULL,
  `category_id` bigint NOT NULL,
  `service_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_product_category_id_665534a2` (`category_id`),
  KEY `evcareapp_tbl_product_service_id_c6114838` (`service_id`)
) ENGINE=MyISAM AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_product`
--

INSERT INTO `evcareapp_tbl_product` (`id`, `name`, `brand`, `description`, `price`, `image`, `stock`, `available`, `category_id`, `service_id`) VALUES
(1, 'battery', 'exide', 'long-lasting', '5000.00', 'products/exide_e3aG5iJ.jpg', 1, 1, 3, 5),
(2, 'tesla battery', 'tesla', 'capacity 180h', '5400.00', 'products/batt_2.jpg', 0, 1, 3, 5),
(3, 'tyre', 'appolo', 'nice', '2500.00', 'products/tyre_2.webp', 3, 1, 1, 5),
(4, 'oil', 'castrol', 'longlife', '250.00', 'products/oil_2.webp', 9, 1, 5, 1),
(5, 'lithuim oil', 'mustard', 'good', '350.00', 'products/oil_3.jpg', 15, 1, 5, 1),
(6, 'Battery', 'Tesla', 'good', '5000.00', 'products/batt_2_D33HMQT.jpg', 4, 1, 3, 1),
(7, 'Wheels', 'appolo', 'longlasting', '2800.00', 'products/tyre_3_duenpRP.jpg', 8, 1, 1, 1),
(8, 'Battery', 'Amaron', 'Efficient', '4568.00', 'products/amaron_bat.jpg', 6, 1, 3, 1),
(9, 'Tyre', 'MRF', 'puncture free', '3000.00', 'products/tyre_2_CNsOgSl.webp', 6, 1, 1, 1),
(10, 'side mirror', 'SGBT', '7*8*12 dimension', '999.00', 'products/side_mirror2.webp', 8, 1, 4, 5),
(11, 'side mirror', 'MFT', 'good', '300.00', 'products/side_mirror_3.jpg', 10, 1, 4, 1),
(12, 'battery 1', 'v gaurd', 'good', '3000.00', 'products/batt_2_2D1RocD.jpg', 8, 1, 3, 1),
(13, 'amr wheel', 'ddd', 'vgvg', '12000.00', 'products/tyre_3_knEILaM.jpg', 7, 1, 1, 1),
(14, 'scoot wheel', 'MRF', 'good', '1500.00', 'products/scoot_tyr_2.jpg', 12, 1, 2, 5),
(15, 'scoot wheel', 'JRF', 'good', '1700.00', 'products/scoot_tyr3.jpg', 12, 1, 2, 5),
(16, 'scoot wheel', 'JRF', 'good', '1700.00', 'products/scoot_tyr3_Ti52HMc.jpg', 12, 1, 2, 5),
(17, 'scoot wheel', 'TRF', 'longlasting', '1234.00', 'products/scoot_tyres.jpg', 8, 1, 2, 5);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_register`
--

DROP TABLE IF EXISTS `evcareapp_tbl_register`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_register` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `pswd` varchar(100) NOT NULL,
  `phn` varchar(100) NOT NULL,
  `plc` varchar(100) NOT NULL,
  `adrs` varchar(100) NOT NULL,
  `gender` varchar(100) NOT NULL,
  `dob` varchar(100) NOT NULL,
  `utype` varchar(100) NOT NULL,
  `location` varchar(100) NOT NULL,
  `v_model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_register`
--

INSERT INTO `evcareapp_tbl_register` (`id`, `name`, `email`, `pswd`, `phn`, `plc`, `adrs`, `gender`, `dob`, `utype`, `location`, `v_model`) VALUES
(1, 'Jeena eldho', 'jeena@gmail.com', '123', '08921634701', 'Vadakkencherry', 'Vadakkencherry', 'female', '2000-05-08', 'user', '11.1078, 76.0549', 'car'),
(2, 'Jisna', 'jisna@gmail.com', '123', '23456789876', 'Thrissur', 'Thrissur', 'female', '2005-05-04', 'user', '10.7738, 76.699307', 'car'),
(3, 'Abhijith', 'abhijith@gmail.com', '123', '67588999887', 'Palakkad', 'Kannambra', 'male', '2002-05-15', 'user', '10.5221, 76.20239', 'car'),
(4, 'Alan', 'alan@gmail.com', '123', '234567895', 'Hydrabad', '112', 'male', '2006-10-10', 'user', '10.521857, 76.203207', 'scooter'),
(5, 'Gopika', 'gopika@gmail.com', '123', '234567898765432', 'Chalakudy', 'olipara', 'female', '2000-11-22', 'user', '10.5221, 76.20239', 'scooter'),
(6, 'admin', 'admin@gmail.com', '123', '', '', '', '', '', 'admin', '', ''),
(7, 'Rahna ', 'rahna@gmail.com', '123', '890453215', 'Koduvayur', '4546', 'female', '2000-10-20', 'user', '10.8796, 76.1006', 'auto'),
(8, 'Nusla', 'nusla@gmail.com', '123', '8754905312', 'Pathiripala', 'Nusla  Manzil', 'female', '2000-01-27', 'user', '10.8796, 76.1006', 'auto'),
(9, 'Anjitha', 'anjitha@gamil.com', '123', '3216549780', 'Kottaii', 'Anju Nivas', 'female', '2000-01-14', 'user', '10.8796, 76.1006', 'scooty'),
(10, 'Farhan', 'farhan@gmail.com', '123', '45678904321', 'Railway colony', 'Farha Manzil', 'female', '2000-09-09', 'user', '10.8796, 76.1006', 'scooty');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_resources`
--

DROP TABLE IF EXISTS `evcareapp_tbl_resources`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_resources` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `chargertypes` varchar(500) NOT NULL,
  `total_parking_spaces` int UNSIGNED NOT NULL,
  `charging_spaces` int UNSIGNED NOT NULL,
  `restrooms_available` tinyint(1) NOT NULL,
  `wifi_available` tinyint(1) NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_resources_station_id_f55b7d08` (`station_id`)
) ;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_service`
--

DROP TABLE IF EXISTS `evcareapp_tbl_service`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_service` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `pswd` varchar(100) NOT NULL,
  `phn` varchar(100) NOT NULL,
  `plc` varchar(100) NOT NULL,
  `adrs` varchar(100) NOT NULL,
  `status` varchar(100) NOT NULL,
  `image` varchar(100) NOT NULL,
  `location` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_service`
--

INSERT INTO `evcareapp_tbl_service` (`id`, `name`, `email`, `pswd`, `phn`, `plc`, `adrs`, `status`, `image`, `location`) VALUES
(1, 'amr', 'amr@gmail.com', '123', '01234567890', 'idukki', '444', 'approved', 'images/amr.jpeg', '10.522202284052803, 76.20286898247159'),
(2, 'devika', 'devika@gmail.com', '123', '2345678909876', 'kottayam', 'Kottayam', 'Rejected', 'images/devika.png', '11.1078, 76.0549'),
(3, 'Wheels', 'wheels@gmail.com', '123', '23445667886', 'Palakkad', '444', 'Rejected', 'images/wheel.jpg', '11.1078, 76.0549'),
(4, 'jyothis', 'jyothis@gmail.com', '123', '4567899900', 'vadakkencherry', 'vadakkencherry', 'pending', 'images/jyothis.jpg', '11.1078, 76.0549'),
(5, 'zion', 'zion@gmail.com', '123', '07432154680', 'alatur', '112', 'approved', 'images/zion_serv.jpg', '10.522215015903532, 76.20297583502273'),
(6, 'Amazon', 'amazon@gmailcom', '123', '37890932212', 'kottamaithanam', 'kottamaithaam', 'approved', 'images/devika_7Q0E0zS.png', '10.8796, 73.1006');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_servicetypes`
--

DROP TABLE IF EXISTS `evcareapp_tbl_servicetypes`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_servicetypes` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `servicetype` varchar(100) NOT NULL,
  `service_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_servicetypes_service_id_17127067` (`service_id`)
) ENGINE=MyISAM AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_servicetypes`
--

INSERT INTO `evcareapp_tbl_servicetypes` (`id`, `servicetype`, `service_id`) VALUES
(1, 'carwash', 5),
(2, 'air checking', 5),
(3, 'battery repair', 5),
(4, 'oil checking', 5),
(5, 'puncture tyre repair', 5),
(6, 'engine repair', 5),
(7, 'oil change', 5),
(8, 'mudflap fitting', 5),
(9, 'painting', 5),
(10, 'battery repair', 1),
(11, 'carwash', 1),
(12, 'air checking', 1),
(13, 'oil checking', 1),
(14, 'puncture tyre repair', 1),
(15, 'pollution checking', 1),
(16, '  painting', 5),
(17, 'polishing', 5),
(18, 'battery repair', 6),
(19, 'vehicle wash', 6),
(20, 'air checking', 6),
(21, 'puncture tyre repair', 6),
(22, 'oil checking', 6),
(23, 'engine repair', 6);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_service_booking`
--

DROP TABLE IF EXISTS `evcareapp_tbl_service_booking`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_service_booking` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `vehicle_type` varchar(100) NOT NULL,
  `time` varchar(100) NOT NULL,
  `date` varchar(100) NOT NULL,
  `status` varchar(100) NOT NULL,
  `service_status` varchar(100) NOT NULL,
  `service_id` bigint DEFAULT NULL,
  `servicetype_id` bigint NOT NULL,
  `user_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_service_booking_service_id_100cea1e` (`service_id`),
  KEY `evcareapp_tbl_service_booking_servicetype_id_74d50035` (`servicetype_id`),
  KEY `evcareapp_tbl_service_booking_user_id_5605e19f` (`user_id`)
) ENGINE=MyISAM AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_service_booking`
--

INSERT INTO `evcareapp_tbl_service_booking` (`id`, `vehicle_type`, `time`, `date`, `status`, `service_status`, `service_id`, `servicetype_id`, `user_id`) VALUES
(1, 'car', '02:40', '2024-05-24', 'completed', 'pending', 1, 11, 1),
(7, 'car', '15:58', '2024-05-27', 'completed', 'pending', 5, 1, 3),
(3, 'car', '10:30', '2024-05-25', 'completed', 'pending', 1, 15, 2),
(4, 'car', '10:50', '2025-04-25', 'completed', 'pending', 1, 11, 2),
(5, 'scooty', '12:30', '2024-05-26', 'completed', 'pending', 5, 8, 4),
(6, 'car', '11:30', '2024-05-24', 'completed', 'pending', 1, 14, 2),
(8, 'scooty', '15:50', '2024-05-28', 'completed', 'pending', 1, 13, 5),
(9, 'scooty', '15:50', '2023-05-28', 'completed', 'pending', 5, 5, 7),
(10, 'car', '14:47', '2024-05-29', 'rejected', 'pending', 1, 15, 7),
(12, 'car', '14:57', '2024-05-30', 'rejected', 'pending', 5, 1, 8),
(13, 'auto', '21:48', '2024-05-30', 'approved', 'pending', 1, 14, 10),
(14, 'auto', '16:26', '2024-05-31', 'rejected', 'pending', 6, 21, 9),
(15, 'car', '16:30', '2024-05-30', 'rejected', 'pending', 6, 18, 10);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_station`
--

DROP TABLE IF EXISTS `evcareapp_tbl_station`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_station` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `pswd` varchar(100) NOT NULL,
  `phn` varchar(100) NOT NULL,
  `plc` varchar(100) NOT NULL,
  `adrs` varchar(100) NOT NULL,
  `status` varchar(100) NOT NULL,
  `image` varchar(100) NOT NULL,
  `location` varchar(100) NOT NULL,
  `franchise_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_station_franchise_id_a00aacb8` (`franchise_id`)
) ENGINE=MyISAM AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_station`
--

INSERT INTO `evcareapp_tbl_station` (`id`, `name`, `email`, `pswd`, `phn`, `plc`, `adrs`, `status`, `image`, `location`, `franchise_id`) VALUES
(1, 'tesla', 'tesla@gmail.com', '123', '01234567890', 'thrissur', '444', 'approved', 'images/tesla.webp', '11.1078, 76.0549', 1),
(2, 'Magneta', 'magneta@gmail.com', '123', '05678431220', 'kottayam', 'Kottayam', 'Rejected', 'images/magneta_kctCeAw.webp', '10.522215015903532, 16.20297583502273', NULL),
(3, 'pulse', 'pulse@gmail.com', '123', '01234567890', 'idukki', 'idukki', 'Rejected', 'images/zion_nn5gKfh.webp', '11.1078, 70.0549', NULL),
(4, 'exide', 'exide@gmail.com', '123', '234567876543', 'kochi', 'kochi', 'approved', 'images/exide.webp', '10.522293354361224, 76.20356433941882', NULL),
(5, 'power', 'power@gmail.com', '123456666', '234567890-', 'kozhikode', 'kozhikode', 'approved', 'images/power.webp', '10.8796, 76.1006', NULL),
(6, 'kseb', 'kseb@gmail.com', '123', '04922268054', 'alathur', 'alatur', 'approved', 'images/kseb.jpg', '11.1078, 76.0549', 1),
(7, 'statiq', 'statiq@gmil.com', '123', '56783421', 'gujarat', 'bhjhjjhj', 'Rejected', 'images/magneta_DmfJKlZ.webp', '10.522293354361224, 76.20356433941882', 1),
(9, 'Kavitha', 'kavitha@gmail.com', '123', '6789321034', 'Palakkad', 'Pathiripala', 'approved', 'images/tesla_vdHubAj.webp', '10.8796, 76.1006', NULL),
(8, 'twister', 'twister@gmail.com', '123', '45678954433455', 'kodungallur', '112', 'pending', 'images/zion_wRjhXsH.webp', '10.522307, 76.202941', 1);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_station_booking`
--

DROP TABLE IF EXISTS `evcareapp_tbl_station_booking`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_station_booking` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `chargertype` varchar(50) NOT NULL,
  `vehicle_model` varchar(20) NOT NULL,
  `price` varchar(50) NOT NULL,
  `status` varchar(50) NOT NULL,
  `booking_time` datetime(6) NOT NULL,
  `station_id` bigint NOT NULL,
  `timeslot_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `booking_id` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_station_booking_station_id_69a5a17d` (`station_id`),
  KEY `evcareapp_tbl_station_booking_timeslot_id_abbde29e` (`timeslot_id`),
  KEY `evcareapp_tbl_station_booking_user_id_7ea50d71` (`user_id`)
) ENGINE=MyISAM AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_station_booking`
--

INSERT INTO `evcareapp_tbl_station_booking` (`id`, `date`, `chargertype`, `vehicle_model`, `price`, `status`, `booking_time`, `station_id`, `timeslot_id`, `user_id`, `booking_id`) VALUES
(25, '2024-05-30', 'fast charger', 'car', '300', 'paid', '2024-05-29 16:56:19.608346', 9, 3602, 9, '4072c1f00e954afeab693cd03d9b5222'),
(26, '2024-05-30', 'fast charger', 'car', '300', 'paid', '2024-05-29 16:56:19.629911', 9, 3603, 9, '4072c1f00e954afeab693cd03d9b5222');

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_station_chargertypes`
--

DROP TABLE IF EXISTS `evcareapp_tbl_station_chargertypes`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_station_chargertypes` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `price` int NOT NULL,
  `chargertype` varchar(100) NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_station_chargertypes_station_id_e4143470` (`station_id`)
) ENGINE=MyISAM AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_station_chargertypes`
--

INSERT INTO `evcareapp_tbl_station_chargertypes` (`id`, `price`, `chargertype`, `station_id`) VALUES
(1, 250, 'type1(slow charger)', 1),
(2, 300, 'type2', 1),
(3, 350, 'fast charger', 1),
(4, 400, 'rapid charger', 1),
(18, 350, 'fast charger', 6),
(17, 300, 'type2', 6),
(16, 250, 'type1', 6),
(10, 250, 'type1', 4),
(11, 300, 'type2', 4),
(20, 200, 'type1', 9),
(13, 350, 'fast charger', 4),
(14, 400, 'rapid charger', 4),
(19, 400, 'rapid charger', 6),
(21, 300, 'fast charger', 9),
(22, 350, 'rapid charger', 9);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_station_payment`
--

DROP TABLE IF EXISTS `evcareapp_tbl_station_payment`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_station_payment` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `date` varchar(100) NOT NULL,
  `total_amt` varchar(100) NOT NULL,
  `card_name` varchar(100) NOT NULL,
  `card_number` varchar(100) NOT NULL,
  `card_date` varchar(100) NOT NULL,
  `card_cvv` varchar(100) NOT NULL,
  `card_expdate` varchar(100) NOT NULL,
  `pay_status` varchar(100) NOT NULL,
  `user_id_id` bigint DEFAULT NULL,
  `booking_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_station_payment_user_id_id_c0c12910` (`user_id_id`),
  KEY `evcareapp_tbl_station_payment_booking_id_c5e96324` (`booking_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_station_stocks`
--

DROP TABLE IF EXISTS `evcareapp_tbl_station_stocks`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_station_stocks` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `total_charging_stations` int UNSIGNED NOT NULL,
  `fast_chargers` int UNSIGNED NOT NULL,
  `standard_chargers` int UNSIGNED NOT NULL,
  `charging_cables_available` int UNSIGNED NOT NULL,
  `type1_cables` int UNSIGNED NOT NULL,
  `type2_cables` int UNSIGNED NOT NULL,
  `ccs_cables` int UNSIGNED NOT NULL,
  `chademo_cables` int UNSIGNED NOT NULL,
  `available_power_capacity_kw` decimal(8,2) NOT NULL,
  `total_parking_spaces` int UNSIGNED NOT NULL,
  `charging_spaces` int UNSIGNED NOT NULL,
  `fully_charged_batteries_available` int UNSIGNED NOT NULL,
  `adapters_available` int UNSIGNED NOT NULL,
  `rfid_cards_available` int UNSIGNED NOT NULL,
  `mobile_apps_available` int UNSIGNED NOT NULL,
  `convenience_store_available` tinyint(1) NOT NULL,
  `restrooms_available` tinyint(1) NOT NULL,
  `wifi_available` tinyint(1) NOT NULL,
  `maintenance_services_available` tinyint(1) NOT NULL,
  `basic_tools_available` tinyint(1) NOT NULL,
  `station_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_station_stocks_station_id_695da68a` (`station_id`)
) ;

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_station_timeslot`
--

DROP TABLE IF EXISTS `evcareapp_tbl_station_timeslot`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_station_timeslot` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `status` varchar(100) NOT NULL,
  `chargertype_id` bigint NOT NULL,
  `station_id` bigint NOT NULL,
  `timeslot_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `evcareapp_tbl_station_timeslot_chargertype_id_384219e8` (`chargertype_id`),
  KEY `evcareapp_tbl_station_timeslot_station_id_0bca23e2` (`station_id`),
  KEY `evcareapp_tbl_station_timeslot_timeslot_id_ad69215b` (`timeslot_id`)
) ENGINE=MyISAM AUTO_INCREMENT=3693 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_station_timeslot`
--

INSERT INTO `evcareapp_tbl_station_timeslot` (`id`, `date`, `status`, `chargertype_id`, `station_id`, `timeslot_id`) VALUES
(3588, '2024-05-30', 'unbooked', 21, 9, 816),
(3589, '2024-05-30', 'unbooked', 21, 9, 815),
(3590, '2024-05-30', 'unbooked', 21, 9, 813),
(3591, '2024-05-30', 'unbooked', 21, 9, 812),
(3592, '2024-05-30', 'unbooked', 21, 9, 811),
(3593, '2024-05-30', 'unbooked', 21, 9, 809),
(3594, '2024-05-30', 'unbooked', 21, 9, 807),
(3595, '2024-05-30', 'unbooked', 21, 9, 806),
(3596, '2024-05-30', 'unbooked', 21, 9, 805),
(3597, '2024-05-30', 'unbooked', 21, 9, 798),
(3598, '2024-05-30', 'unbooked', 21, 9, 797),
(3599, '2024-05-30', 'unbooked', 21, 9, 796),
(3600, '2024-05-30', 'unbooked', 21, 9, 795),
(3601, '2024-05-30', 'unbooked', 21, 9, 794),
(3602, '2024-05-30', 'booked', 21, 9, 793),
(3603, '2024-05-30', 'booked', 21, 9, 791),
(3604, '2024-05-30', 'unbooked', 21, 9, 790),
(3605, '2024-05-30', 'unbooked', 21, 9, 788),
(3606, '2024-05-30', 'unbooked', 21, 9, 786),
(3607, '2024-05-30', 'unbooked', 21, 9, 785),
(3608, '2024-05-30', 'unbooked', 21, 9, 784),
(3609, '2024-05-30', 'unbooked', 21, 9, 783),
(3610, '2024-05-30', 'unbooked', 21, 9, 780),
(3611, '2024-05-30', 'unbooked', 21, 9, 779),
(3612, '2024-05-30', 'unbooked', 21, 9, 777),
(3613, '2024-05-30', 'unbooked', 21, 9, 776),
(3614, '2024-05-30', 'unbooked', 21, 9, 775),
(3615, '2024-05-30', 'unbooked', 21, 9, 769),
(3616, '2024-05-30', 'unbooked', 22, 9, 816),
(3617, '2024-05-30', 'unbooked', 22, 9, 815),
(3618, '2024-05-30', 'unbooked', 22, 9, 814),
(3619, '2024-05-30', 'unbooked', 22, 9, 813),
(3620, '2024-05-30', 'unbooked', 22, 9, 808),
(3621, '2024-05-30', 'unbooked', 22, 9, 807),
(3622, '2024-05-30', 'unbooked', 22, 9, 806),
(3623, '2024-05-30', 'unbooked', 22, 9, 805),
(3624, '2024-05-30', 'unbooked', 22, 9, 804),
(3625, '2024-05-30', 'unbooked', 22, 9, 803),
(3626, '2024-05-30', 'unbooked', 22, 9, 798),
(3627, '2024-05-30', 'unbooked', 22, 9, 797),
(3628, '2024-05-30', 'unbooked', 22, 9, 795),
(3629, '2024-05-30', 'unbooked', 22, 9, 794),
(3630, '2024-05-30', 'unbooked', 22, 9, 793),
(3631, '2024-05-30', 'unbooked', 22, 9, 792),
(3632, '2024-05-30', 'unbooked', 22, 9, 791),
(3633, '2024-05-30', 'unbooked', 22, 9, 788),
(3634, '2024-05-30', 'unbooked', 22, 9, 786),
(3635, '2024-05-30', 'unbooked', 22, 9, 783),
(3636, '2024-05-30', 'unbooked', 22, 9, 782),
(3637, '2024-05-30', 'unbooked', 22, 9, 781),
(3638, '2024-05-30', 'unbooked', 22, 9, 780),
(3639, '2024-05-30', 'unbooked', 22, 9, 779),
(3640, '2024-05-30', 'unbooked', 22, 9, 776),
(3641, '2024-05-30', 'unbooked', 22, 9, 775),
(3642, '2024-05-30', 'unbooked', 22, 9, 774),
(3643, '2024-05-30', 'unbooked', 22, 9, 770),
(3644, '2024-05-30', 'unbooked', 22, 9, 769),
(3645, '2024-05-30', 'unbooked', 20, 9, 816),
(3646, '2024-05-30', 'unbooked', 20, 9, 815),
(3647, '2024-05-30', 'unbooked', 20, 9, 814),
(3648, '2024-05-30', 'unbooked', 20, 9, 813),
(3649, '2024-05-30', 'unbooked', 20, 9, 812),
(3650, '2024-05-30', 'unbooked', 20, 9, 811),
(3651, '2024-05-30', 'unbooked', 20, 9, 810),
(3652, '2024-05-30', 'unbooked', 20, 9, 809),
(3653, '2024-05-30', 'unbooked', 20, 9, 808),
(3654, '2024-05-30', 'unbooked', 20, 9, 807),
(3655, '2024-05-30', 'unbooked', 20, 9, 806),
(3656, '2024-05-30', 'unbooked', 20, 9, 805),
(3657, '2024-05-30', 'unbooked', 20, 9, 804),
(3658, '2024-05-30', 'unbooked', 20, 9, 803),
(3659, '2024-05-30', 'unbooked', 20, 9, 802),
(3660, '2024-05-30', 'unbooked', 20, 9, 801),
(3661, '2024-05-30', 'unbooked', 20, 9, 800),
(3662, '2024-05-30', 'unbooked', 20, 9, 799),
(3663, '2024-05-30', 'unbooked', 20, 9, 798),
(3664, '2024-05-30', 'unbooked', 20, 9, 797),
(3665, '2024-05-30', 'unbooked', 20, 9, 796),
(3666, '2024-05-30', 'unbooked', 20, 9, 795),
(3667, '2024-05-30', 'unbooked', 20, 9, 794),
(3668, '2024-05-30', 'unbooked', 20, 9, 793),
(3669, '2024-05-30', 'unbooked', 20, 9, 792),
(3670, '2024-05-30', 'unbooked', 20, 9, 791),
(3671, '2024-05-30', 'unbooked', 20, 9, 790),
(3672, '2024-05-30', 'unbooked', 20, 9, 789),
(3673, '2024-05-30', 'unbooked', 20, 9, 788),
(3674, '2024-05-30', 'unbooked', 20, 9, 787),
(3675, '2024-05-30', 'unbooked', 20, 9, 786),
(3676, '2024-05-30', 'unbooked', 20, 9, 785),
(3677, '2024-05-30', 'unbooked', 20, 9, 784),
(3678, '2024-05-30', 'unbooked', 20, 9, 783),
(3679, '2024-05-30', 'unbooked', 20, 9, 782),
(3680, '2024-05-30', 'unbooked', 20, 9, 781),
(3681, '2024-05-30', 'unbooked', 20, 9, 780),
(3682, '2024-05-30', 'unbooked', 20, 9, 779),
(3683, '2024-05-30', 'unbooked', 20, 9, 778),
(3684, '2024-05-30', 'unbooked', 20, 9, 777),
(3685, '2024-05-30', 'unbooked', 20, 9, 776),
(3686, '2024-05-30', 'unbooked', 20, 9, 775),
(3687, '2024-05-30', 'unbooked', 20, 9, 774),
(3688, '2024-05-30', 'unbooked', 20, 9, 773),
(3689, '2024-05-30', 'unbooked', 20, 9, 772),
(3690, '2024-05-30', 'unbooked', 20, 9, 771),
(3691, '2024-05-30', 'unbooked', 20, 9, 770),
(3692, '2024-05-30', 'unbooked', 20, 9, 769);

-- --------------------------------------------------------

--
-- Table structure for table `evcareapp_tbl_timeslot`
--

DROP TABLE IF EXISTS `evcareapp_tbl_timeslot`;
CREATE TABLE IF NOT EXISTS `evcareapp_tbl_timeslot` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `timeslot` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=817 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `evcareapp_tbl_timeslot`
--

INSERT INTO `evcareapp_tbl_timeslot` (`id`, `timeslot`) VALUES
(816, '23:30 - 00:00'),
(815, '23:00 - 23:30'),
(814, '22:30 - 23:00'),
(813, '22:00 - 22:30'),
(812, '21:30 - 22:00'),
(811, '21:00 - 21:30'),
(810, '20:30 - 21:00'),
(809, '20:00 - 20:30'),
(808, '19:30 - 20:00'),
(807, '19:00 - 19:30'),
(806, '18:30 - 19:00'),
(805, '18:00 - 18:30'),
(804, '17:30 - 18:00'),
(803, '17:00 - 17:30'),
(802, '16:30 - 17:00'),
(801, '16:00 - 16:30'),
(800, '15:30 - 16:00'),
(799, '15:00 - 15:30'),
(798, '14:30 - 15:00'),
(797, '14:00 - 14:30'),
(796, '13:30 - 14:00'),
(795, '13:00 - 13:30'),
(794, '12:30 - 13:00'),
(793, '12:00 - 12:30'),
(792, '11:30 - 12:00'),
(791, '11:00 - 11:30'),
(790, '10:30 - 11:00'),
(789, '10:00 - 10:30'),
(788, '09:30 - 10:00'),
(787, '09:00 - 09:30'),
(786, '08:30 - 09:00'),
(785, '08:00 - 08:30'),
(784, '07:30 - 08:00'),
(783, '07:00 - 07:30'),
(782, '06:30 - 07:00'),
(781, '06:00 - 06:30'),
(780, '05:30 - 06:00'),
(779, '05:00 - 05:30'),
(778, '04:30 - 05:00'),
(777, '04:00 - 04:30'),
(776, '03:30 - 04:00'),
(775, '03:00 - 03:30'),
(774, '02:30 - 03:00'),
(773, '02:00 - 02:30'),
(772, '01:30 - 02:00'),
(771, '01:00 - 01:30'),
(770, '00:30 - 01:00'),
(769, '00:00 - 00:30');
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
