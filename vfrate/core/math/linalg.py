
import cv2
import numpy as np
import scipy.interpolate



def most_distant_point_for_angle(points: np.ndarray, angle:float):
    """
    Find the most distant point for the given angle
    """

    direction = np.array([np.cos(np.pi*angle/180), np.sin(np.pi*angle/180)])
    projections = points @ direction.reshape(2, 1)

    return np.argmax(projections)


def most_distant_points_for_angles(points: np.ndarray, angles:np.ndarray):
    """
    Find the most distant points for the given angles
    """
    
    return np.array([most_distant_point_for_angle(points, angle) for angle in angles])


def projection(arr: np.ndarray, source: np.ndarray, destination: np.ndarray, method='cubic'):
    """
    Compute a grid point (source -> destination) based projection/transformation for the given input 
    """
    
    Y, X = np.mgrid[0:arr.shape[0]:1, 0:arr.shape[1]:1]
    interpolation_grid = scipy.interpolate.griddata(destination, source, (X, Y), method=method)

    map_x = interpolation_grid[:,:,0].astype('float32')
    map_y = interpolation_grid[:,:,1].astype('float32')

    interpolation = cv2.INTER_CUBIC if method == 'cubic' else cv2.INTER_LINEAR

    return cv2.remap(arr, map_x, map_y, interpolation, borderMode=cv2.BORDER_CONSTANT)


def linear_combination(points: np.ndarray):
    """
    Express the given points based on the linear combination of the first and last point
    
    Deflections to the line are given by a normal vector scaling
    """

    basis = points[-1] - points[0]
    coefficients = np.array([(np.dot(point - points[0], basis) / np.dot(basis, basis)) for point in points])
    
    basis_norm = np.linalg.norm(basis)
    normals = np.array([np.abs(np.cross(basis, point - points[0])) / basis_norm for point in points])

    return coefficients[:-1], normals[:-1]


def inverse_linear_combination(a: np.ndarray, b: np.ndarray, coefficients: np.ndarray, normals: np.ndarray, basis_norm=None):
    """
    Use coefficients and normals to compute the euclidean positions of points based on the linear combination of a and b.

    The basis norm can be substituded, e.g. by the distance of the original points
    """
    
    basis = b - a

    if basis_norm is None:
        basis_norm = np.linalg.norm(basis)

    normal_vector = np.array([-basis[1], basis[0]]) / basis_norm
    points = [a + c * basis + n * normal_vector for c, n in zip(coefficients, normals)]

    return np.array(points)
